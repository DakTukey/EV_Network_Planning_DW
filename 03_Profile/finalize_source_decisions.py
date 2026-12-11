"""Step 2 read-only source validation; writes evidence only, never source or DB."""
from pathlib import Path
import sys, json, hashlib, tarfile, io, platform
sys.stdout.reconfigure(encoding='utf-8')
from datetime import datetime, timezone, timedelta
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tmp/step2_libs'), str(ROOT/'tmp/hf_audit_libs')]
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
import pyarrow.parquet as pq
import h3, shapely, rasterio, zstandard
from rasterio.windows import from_bounds, Window

SRC = ROOT/'vgreen-charging-siting-data'
OUT = Path(__file__).parent/'results/step2'
OUT.mkdir(parents=True, exist_ok=True)
def dump(name, obj):
    (OUT/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=lambda x: x.item() if isinstance(x,np.generic) else str(x)), encoding='utf-8')
def csv(name, df): df.to_csv(OUT/name,index=False,encoding='utf-8-sig')
def sha(p):
    dig=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(4*1024*1024),b''): dig.update(chunk)
    return dig.hexdigest()
paths={'stations':'interim/canonical/stations','population':'interim/worldpop/worldpop_pop_2025_h3.parquet','communes':'interim/vnsdi/communes.parquet','bridge':'interim/admin/cell_commune.parquet','roads':'interim/osm/osm_roads_h3.parquet','candidates':'processed/candidate_sites.parquet'}
tables={}; manifests=[]; dictionary=[]
for name,rel in paths.items():
    p=SRC/rel
    tab=ds.dataset(p,format='parquet',partitioning='hive').to_table() if p.is_dir() else pq.ParquetFile(p).read()
    tables[name]=tab.to_pandas()
    for field in tab.schema:
        dictionary.append({'source':name,'path':rel,'column':field.name,'type':str(field.type),'rows':len(tab),'nulls':tab[field.name].null_count})
    for f in sorted(p.rglob('*.parquet')) if p.is_dir() else [p]:
        manifests.append({'path':f.relative_to(SRC).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f)})
for rel in ['README.md','raw/MANIFEST.json','interim/evcs_timeseries.tar.zst','raw/worldpop/vnm_pop_2025_CN_100m_R2024B_v1.tif','processed/candidate_sites_qa.json','interim/vnsdi/communes_report.json','interim/admin/province_crosswalk.csv']:
    f=SRC/rel; manifests.append({'path':rel,'bytes':f.stat().st_size,'sha256':sha(f)})
prior=json.loads((OUT.parent/'source_manifest.json').read_text(encoding='utf-8'))
prior_map={r['path']:r['sha256'] for r in prior}
changed=[m['path'] for m in manifests if m['path'] in prior_map and m['sha256']!=prior_map[m['path']]]
assert not changed, f'Sources changed since previous audit: {changed}'
dump('selected_source_manifest.json',manifests); csv('source_columns.csv',pd.DataFrame(dictionary))
st,pop,comm,bridge,roads,cand=[tables[k] for k in paths]
assert st.station_code.is_unique and st.station_id.is_unique
assert pop.h3_r8.is_unique and comm.maxa.is_unique and roads.h3_r8.is_unique and cand.candidate_id.is_unique
assert not bridge.duplicated(['h3_r8','commune_code']).any()
aoi_comm=comm[comm.matinh.eq('48')].copy()
geo=shapely.from_wkb(aoi_comm.geom_wkb.to_numpy())
aoi_geom=shapely.union_all(geo)
# Geometry is expected in WGS84 lon/lat; fail rather than silently mix CRS.
assert -180<=aoi_geom.bounds[0]<=180 and -90<=aoi_geom.bounds[1]<=90
assert shapely.is_valid(aoi_geom)
ab=bridge[bridge.commune_code.isin(aoi_comm.maxa)]
aw=ab.groupby('h3_r8').w.sum()
ap=pop.set_index('h3_r8')['pop'].reindex(aw.index)
missing=ap[ap.isna()].index.tolist()
known=ap.dropna().index
weights=(ap.loc[known]*aw.loc[known]).to_numpy()
csv('aoi_communes.csv',aoi_comm.drop(columns=['geom_wkb']))
csv('population_scope.csv',pd.DataFrame({'h3_r8':aw.index,'aoi_weight':aw.values,'population_source':ap.values,'allocated_population':(ap*aw).values,'status':np.where(ap.isna(),'UNKNOWN_POPULATION','KNOWN_POPULATION')}))
csv('population_without_admin.csv',pop[~pop.h3_r8.isin(bridge.h3_r8)])
print('Core tables, hashes, AOI and source dictionary checked',flush=True)

finite=np.isfinite(st.lat)&np.isfinite(st.lng)&st.lat.between(-90,90)&st.lng.between(-180,180)
supply=st.is_operational&st.access.eq('PUBLIC')&st.is_primary&st.coord_resolved
car=supply&st.vehicle_class.eq('CAR')&finite
suspect=st.quality_flags.map(lambda x:'DUP_COORD_SUSPECT' in x)
strict=car&st.op_status.eq('OPERATIONAL')&~suspect
installed=car&st.op_status.isin(['OPERATIONAL','MAINTENANCE'])&~suspect
withsuspect=car&st.op_status.eq('OPERATIONAL')
flags=st[['station_id','station_code','admin_l1_code','op_status','vehicle_class','lat','lng']].copy()
flags['source_supply']=supply; flags['foundation_car']=car; flags['baseline_main']=strict; flags['baseline_installed']=installed; flags['baseline_with_suspect']=withsuspect
flags['exclusion_reasons']=[';'.join(k for k,v in [('NOT_PUBLIC',r.access!='PUBLIC'),('NON_PRIMARY',not r.is_primary),('COORD_UNRESOLVED',not r.coord_resolved),('NOT_CAR',r.vehicle_class!='CAR'),('INVALID_COORD',not finite.iloc[i]),('SOURCE_OPERATIONAL_FALSE',not r.is_operational),('STATUS_NOT_OPERATIONAL',r.op_status!='OPERATIONAL'),('DUP_COORD_SUSPECT',suspect.iloc[i])] if v) for i,r in enumerate(st.itertuples())]
csv('station_selection.csv',flags)
candidate_aoi=cand[cand.admin_l1_code.eq('48')].copy()
candidate_aoi['inside_polygon']=shapely.covers(aoi_geom,shapely.points(candidate_aoi.lng,candidate_aoi.lat))
candidate_aoi['selected']=(~candidate_aoi.is_existing)&candidate_aoi.anchor_type.ne('gapfill_synthetic')&candidate_aoi.inside_polygon
csv('candidate_selection.csv',candidate_aoi)
selected=candidate_aoi[candidate_aoi.selected].sort_values('candidate_id')
assert len(selected)>1
spatial_check=st[car&st.admin_l1_code.eq('48')].copy()
spatial_check['inside_aoi_polygon']=shapely.covers(aoi_geom,shapely.points(spatial_check.lng,spatial_check.lat))
csv('station_aoi_geometry_check.csv',spatial_check[['station_id','station_code','admin_l1_code','lat','lng','inside_aoi_polygon']])

# Inspect every absent H3 cell against native raster pixel centres, not just one point.
# Nodata remains unknown even for a constrained raster; no population is invented.
raster_rows=[]
with rasterio.open(SRC/'raw/worldpop/vnm_pop_2025_CN_100m_R2024B_v1.tif') as ras:
    raster_meta={'crs':str(ras.crs),'width':ras.width,'height':ras.height,'nodata':ras.nodata,'transform':list(ras.transform),'dtype':ras.dtypes[0]}
    assert ras.crs.to_epsg()==4326
    for cell in missing+list(known[::max(1,len(known)//30)][:30]):
        boundary=h3.cell_to_boundary(cell); ys,xs=zip(*boundary)
        win=from_bounds(min(xs),min(ys),max(xs),max(ys),ras.transform)
        c0=max(0,int(np.floor(win.col_off))-1); r0=max(0,int(np.floor(win.row_off))-1)
        c1=min(ras.width,int(np.ceil(win.col_off+win.width))+1); r1=min(ras.height,int(np.ceil(win.row_off+win.height))+1)
        if c1<=c0 or r1<=r0:
            raster_rows.append({'h3_r8':cell,'is_missing_record':cell in missing,'classification':'OUTSIDE_RASTER','pixel_centres':0}); continue
        arr=ras.read(1,window=Window(c0,r0,c1-c0,r1-r0),masked=True)
        rr,cc=np.meshgrid(np.arange(r0,r1),np.arange(c0,c1),indexing='ij')
        lon=ras.transform.c+(cc+.5)*ras.transform.a; lat=ras.transform.f+(rr+.5)*ras.transform.e
        belongs=np.array([h3.latlng_to_cell(float(y),float(x),8)==cell for y,x in zip(lat.ravel(),lon.ravel())]).reshape(arr.shape)
        vals=arr.data[belongs]; invalid=np.ma.getmaskarray(arr)[belongs]|~np.isfinite(vals)
        valid=vals[~invalid]; positive=valid[valid>0]
        category='POSITIVE_PIXELS' if len(positive) else 'NODATA_ONLY' if not len(valid) else 'ZERO_WITH_NODATA' if invalid.any() else 'VALID_ZERO_ONLY'
        raster_rows.append({'h3_r8':cell,'is_missing_record':cell in missing,'classification':category,'pixel_centres':int(belongs.sum()),'nodata_pixels':int(invalid.sum()),'valid_pixels':len(valid),'positive_pixels':len(positive),'population_sum_valid_pixels':float(valid.astype('float64').sum()),'source_h3_population':float(ap.loc[cell]) if pd.notna(ap.loc[cell]) else None})
csv('raster_missing_population_check.csv',pd.DataFrame(raster_rows))
print('Raster missing-cell inspection complete',flush=True)

def distances(a,b):
    dlat=a[:,None,0]-b[None,:,0]; dlon=a[:,None,1]-b[None,:,1]
    v=np.sin(dlat/2)**2+np.cos(a[:,None,0])*np.cos(b[None,:,0])*np.sin(dlon/2)**2
    return 6371.0088*2*np.arcsin(np.sqrt(np.clip(v,0,1)))
xy=np.radians(np.array([h3.cell_to_latlng(c) for c in known]))
cd=distances(xy,np.radians(selected[['lat','lng']].to_numpy()))
coverage=[]; gains=[]
reuse_spatial='--reuse-spatial' in sys.argv
if reuse_spatial:
    assert (OUT/'coverage_sensitivity.csv').is_file() and (OUT/'candidate_sensitivity.csv').is_file()
    print('Reusing spatial evidence after unchanged-source hash check',flush=True)
for name,mask in ([] if reuse_spatial else [('OPERATIONAL_CLEAN',strict),('INSTALLED_CLEAN',installed),('OPERATIONAL_WITH_SUSPECT',withsuspect)]):
    pts=np.radians(st.loc[mask,['lat','lng']].to_numpy())
    nearest=np.concatenate([distances(xy[i:i+128],pts).min(axis=1) for i in range(0,len(xy),128)])
    previous=-1
    for radius in (1,3,5):
        covered=nearest<=radius; total=float(weights.sum()); cp=float(weights[covered].sum())
        assert cp>=previous; previous=cp
        coverage.append({'baseline':name,'radius_km':radius,'national_stations':int(mask.sum()),'aoi_label_stations':int((mask&st.admin_l1_code.eq('48')).sum()),'known_population':total,'covered_population':cp,'uncovered_population':total-cp,'coverage_rate_known_population':cp/total})
        for j,c in enumerate(selected.itertuples()):
            reach=cd[:,j]<=radius; gain=float(weights[reach&~covered].sum()); overlap=float(weights[reach&covered].sum())
            assert gain>=0 and gain<=total-cp+1e-6
            assert abs(gain+overlap-float(weights[reach].sum()))<1e-6
            gains.append({'baseline':name,'radius_km':radius,'candidate_id':c.candidate_id,'anchor_type':c.anchor_type,'additional_population':gain,'overlap_population':overlap,'after_coverage_rate_known_population':(cp+gain)/total})
    print('Spatial sensitivity:',name,flush=True)
if not reuse_spatial:
    csv('coverage_sensitivity.csv',pd.DataFrame(coverage)); csv('candidate_sensitivity.csv',pd.DataFrame(gains))

# Stream the archive. Never extract archive-controlled paths to disk.
tele=[]; weight_totals={cap:{'car_seconds':0.,'covered_seconds':0.} for cap in (300,900,1800)}
included_codes=set(st.loc[car,'station_code']); all_codes=set(st.station_code)
with (SRC/'interim/evcs_timeseries.tar.zst').open('rb') as fh:
    with zstandard.ZstdDecompressor().stream_reader(fh) as z:
        with tarfile.open(fileobj=z,mode='r|') as tar:
            for member in tar:
                if not member.isfile() or not member.name.endswith('.csv'): continue
                frame=pd.read_csv(io.BytesIO(tar.extractfile(member).read()))
                assert list(frame.columns)==['timestamp','n_cars_charging'], member.name
                code=Path(member.name).stem
                ts=pd.to_numeric(frame.timestamp,errors='coerce').to_numpy(dtype='float64')
                cars=pd.to_numeric(frame.n_cars_charging,errors='coerce').to_numpy(dtype='float64')
                invalid=~np.isfinite(ts)|~np.isfinite(cars)|(ts<=0)|(cars<0)|(cars!=np.floor(cars))|(ts!=np.floor(ts))
                assert not invalid.any(),member.name
                gaps=np.diff(ts)/1000
                duplicates=int(pd.Series(ts).duplicated().sum()); outorder=int((gaps<0).sum())
                assert not duplicates and not outorder,member.name
                included=code in included_codes
                tele.append({'station_code':code,'rows':len(frame),'included_foundation':included,'matches_canonical':code in all_codes,'first_timestamp_ms':int(ts.min()),'last_timestamp_ms':int(ts.max()),'duplicate_timestamps':duplicates,'out_of_order':outorder,'invalid_rows':int(invalid.sum()),'zero_only':bool((cars==0).all()),'median_gap_seconds':float(np.median(gaps)) if len(gaps) else None,'max_gap_seconds':float(gaps.max()) if len(gaps) else None,'gaps_over_900s':int((gaps>900).sum()),'max_cars':float(cars.max())})
                if included:
                    # UTC+7 has integer-hour offset: hour-end milliseconds identical modulo 1h.
                    until_hour_end=3600000-(ts%3600000)
                    until_next=np.r_[np.diff(ts),np.inf]
                    for cap, totals in weight_totals.items():
                        duration=np.minimum(np.minimum(until_hour_end,until_next),cap*1000)/1000
                        totals['covered_seconds']+=float(duration.sum())
                        totals['car_seconds']+=float(np.dot(duration,cars))
                if len(tele)%4000==0: print('Telemetry files checked:',len(tele),flush=True)
tf=pd.DataFrame(tele); assert tf.station_code.is_unique
csv('telemetry_station_profile.csv',tf)
for cap,val in weight_totals.items(): val['average_cars_during_modelled_covered_time']=val['car_seconds']/val['covered_seconds'] if val['covered_seconds'] else None
dump('telemetry_gap_cap_sensitivity.json',weight_totals)
print('Telemetry archive checked',len(tf),'files',flush=True)

roadcols=[c for c in roads if c.startswith('m_')]
assert (roads[roadcols].fillna(0)>=0).all().all()
road_aoi=pd.DataFrame({'h3_r8':aw.index}).merge(roads[['h3_r8']+roadcols],on='h3_r8',how='left',validate='one_to_one')
road_aoi['has_road_record']=road_aoi.h3_r8.isin(roads.h3_r8)
road_aoi['road_length_m']=road_aoi[roadcols].sum(axis=1,min_count=1)
csv('aoi_road_context.csv',road_aoi)
missing_df=pd.DataFrame(raster_rows); missing_df=missing_df[missing_df.is_missing_record]
summary={'checked_at':datetime.now(timezone(timedelta(hours=7))).isoformat(),'source_hashes_unchanged_since_prior_audit':True,'aoi':{'code':'48','name':str(aoi_comm.tentinh.iloc[0]),'communes':len(aoi_comm),'geometry_bounds':list(aoi_geom.bounds),'effective_dates':aoi_comm.ngayhieuluc.astype(str).unique().tolist(),'publication_dates':aoi_comm.ngayxuatban.astype(str).unique().tolist(),'communes_without_bridge':aoi_comm.loc[~aoi_comm.maxa.isin(ab.commune_code),['maxa','tenxa']].to_dict('records'),'known_population_cells':len(known),'unknown_population_cells':len(missing),'known_allocated_population':float(weights.sum()),'source_labelled_candidate_rows':len(candidate_aoi),'selected_candidates':len(selected),'new_non_synthetic_outside_polygon':int(((~candidate_aoi.is_existing)&candidate_aoi.anchor_type.ne('gapfill_synthetic')&~candidate_aoi.inside_polygon).sum()),'car_stations_labelled_aoi_outside_polygon':int((~spatial_check.inside_aoi_polygon).sum())},'raster':raster_meta,'missing_population_classifications':missing_df.classification.value_counts().to_dict(),'missing_population_positive_pixel_sum':float(missing_df.population_sum_valid_pixels.fillna(0).sum()),'population_policy':'Never impute nodata as zero. Coverage denominator is known 2025 H3 population allocated by source w; unknown cells and communes with no bridge remain explicitly out of measured coverage scope.','station_counts':{'canonical':len(st),'old_source_supply':int(supply.sum()),'foundation_car':int(car.sum()),'main_operational_clean':int(strict.sum()),'sensitivity_installed_clean':int(installed.sum()),'sensitivity_operational_with_suspect':int(withsuspect.sum())},'telemetry':{'files':len(tf),'rows':int(tf.rows.sum()),'unmatched_canonical':int((~tf.matches_canonical).sum()),'included_files':int(tf.included_foundation.sum()),'included_rows':int(tf.loc[tf.included_foundation,'rows'].sum()),'excluded_files':int((~tf.included_foundation).sum()),'first_local':datetime.fromtimestamp(tf.first_timestamp_ms.min()/1000,timezone(timedelta(hours=7))).isoformat(),'last_local':datetime.fromtimestamp(tf.last_timestamp_ms.max()/1000,timezone(timedelta(hours=7))).isoformat(),'duplicate_timestamps':int(tf.duplicate_timestamps.sum()),'invalid_rows':int(tf.invalid_rows.sum()),'median_station_median_gap_seconds':float(tf.median_gap_seconds.median()),'max_gap_seconds':float(tf.max_gap_seconds.max()),'gap_cap_sensitivity':weight_totals},'roads':{'length_columns':roadcols,'aoi_cells_missing_road_record':int((~road_aoi.has_road_record).sum()),'unit':'metres, source m_* classes; do not add bridge_m or lane_m_*'},'runtime':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'rasterio':rasterio.__version__,'h3':h3.__version__,'shapely':shapely.__version__,'zstandard':zstandard.__version__}}
dump('decision_checks.json',summary)
print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
