"""Finish national source decisions; read-only source audit, no DW mutations."""
from pathlib import Path
import sys, json, hashlib, time
from datetime import datetime, timezone, timedelta
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tmp/step2_libs'),str(ROOT/'tmp/hf_audit_libs')]
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
import pyarrow.parquet as pq
import shapely, h3, rasterio
from rasterio.windows import from_bounds, Window
HERE=Path(__file__).parent; SRC=ROOT/'vgreen-charging-siting-data'
OUT=HERE/'results/step2_v2'; OUT.mkdir(parents=True,exist_ok=True)
start=time.perf_counter()
def dump(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else str(x)),encoding='utf-8')
def csv(name,df): df.to_csv(OUT/name,index=False,encoding='utf-8-sig')
def sha(p):
    d=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''): d.update(b)
    return d.hexdigest()
manifest=json.loads((HERE/'results/step2/selected_source_manifest.json').read_text(encoding='utf-8'))
for m in manifest:
    p=SRC/m['path']; assert p.stat().st_size==m['bytes'] and sha(p)==m['sha256'],m['path']
dump('selected_source_manifest.json',manifest)
print('All selected-source hashes unchanged; telemetry evidence reusable',flush=True)
def read(rel): return pq.ParquetFile(SRC/rel).read().to_pandas()
st=ds.dataset(SRC/'interim/canonical/stations',format='parquet',partitioning='hive').to_table().to_pandas()
pop=read('interim/worldpop/worldpop_pop_2025_h3.parquet'); comm=read('interim/vnsdi/communes.parquet')
br=read('interim/admin/cell_commune.parquet'); cand=read('processed/candidate_sites.parquet'); roads=read('interim/osm/osm_roads_h3.parquet')
assert st.station_id.is_unique and st.station_code.is_unique and comm.maxa.is_unique and pop.h3_r8.is_unique
assert br.commune_code.isin(comm.maxa).all() and not br.duplicated(['h3_r8','commune_code']).any()
assert np.isfinite(br.w).all() and br.w.between(0,1).all()
assert abs(br.groupby('h3_r8').w.sum()-1).max()<1e-9
assert np.isfinite(pop['pop']).all() and pop['pop'].ge(0).all()
joined=br.merge(comm[['maxa','matinh','tentinh']],left_on='commune_code',right_on='maxa',validate='many_to_one').merge(pop,on='h3_r8',how='left',validate='many_to_one')
joined['allocated_population']=joined['pop']*joined.w
missing=sorted(set(br.h3_r8)-set(pop.h3_r8))
known=pop[pop.h3_r8.isin(br.h3_r8)].copy().reset_index(drop=True)
sample=set()
for _,g in joined[joined['pop'].notna()].groupby('matinh'):
    ids=sorted(g.h3_r8.unique()); sample.update([ids[0],ids[len(ids)//2],ids[-1]])
popmap=pop.set_index('h3_r8')['pop']; missing_set=set(missing)
raster_rows=[]
with rasterio.open(SRC/'raw/worldpop/vnm_pop_2025_CN_100m_R2024B_v1.tif') as ras:
    assert ras.crs.to_epsg()==4326
    raster_meta={'crs':str(ras.crs),'nodata':ras.nodata,'shape':[ras.height,ras.width]}
    for i,cell in enumerate(missing+sorted(sample)):
        yy,xx=zip(*h3.cell_to_boundary(cell)); win=from_bounds(min(xx),min(yy),max(xx),max(yy),ras.transform)
        c0=max(0,int(np.floor(win.col_off))-1);r0=max(0,int(np.floor(win.row_off))-1)
        c1=min(ras.width,int(np.ceil(win.col_off+win.width))+1);r1=min(ras.height,int(np.ceil(win.row_off+win.height))+1)
        record={'h3_r8':cell,'missing_record':cell in missing_set,'source_pop':None if cell in missing_set else float(popmap.loc[cell])}
        if c1<=c0 or r1<=r0: record.update(classification='OUTSIDE_RASTER',pixel_centres=0,valid_pixels=0,nodata_pixels=0,positive_pixels=0,raster_sum=None)
        else:
            arr=ras.read(1,window=Window(c0,r0,c1-c0,r1-r0),masked=True)
            rr,cc=np.meshgrid(np.arange(r0,r1),np.arange(c0,c1),indexing='ij')
            x=ras.transform.c+(cc+.5)*ras.transform.a;y=ras.transform.f+(rr+.5)*ras.transform.e
            inside=np.array([h3.latlng_to_cell(float(a),float(b),8)==cell for a,b in zip(y.ravel(),x.ravel())]).reshape(arr.shape)
            values=arr.data[inside];invalid=np.ma.getmaskarray(arr)[inside]|~np.isfinite(values)
            valid=values[~invalid];pos=valid[valid>0]
            assert not (valid<0).any()
            kind='NO_PIXEL_CENTRES' if not len(values) else 'POSITIVE_PIXELS' if len(pos) else 'NODATA_ONLY' if not len(valid) else 'ZERO_WITH_NODATA' if invalid.any() else 'VALID_ZERO_ONLY'
            record.update(classification=kind,pixel_centres=len(values),valid_pixels=len(valid),nodata_pixels=int(invalid.sum()),positive_pixels=len(pos),raster_sum=float(valid.astype('float64').sum()) if len(valid) else None)
        raster_rows.append(record)
        if (i+1)%2000==0: print('Raster cells checked:',i+1,flush=True)
rf=pd.DataFrame(raster_rows);csv('raster_population_check.csv',rf)
assert len(rf[rf.missing_record])==len(missing)
sample_diff=float((rf.loc[~rf.missing_record,'raster_sum']-rf.loc[~rf.missing_record,'source_pop']).abs().max())
assert sample_diff<1e-6
missing_by_province=joined[joined['pop'].isna()].merge(rf[rf.missing_record][['h3_r8','classification']],on='h3_r8',validate='many_to_one')
csv('missing_population_by_province.csv',missing_by_province.groupby(['matinh','tentinh','classification'],as_index=False).agg(distinct_cells=('h3_r8','nunique')))
csv('population_unallocated.csv',pop[~pop.h3_r8.isin(br.h3_r8)])
csv('communes_without_bridge.csv',comm.loc[~comm.maxa.isin(br.commune_code)].drop(columns=['geom_wkb']))
print('Raster classification:',rf[rf.missing_record].classification.value_counts().to_dict(),flush=True)

# Resolve candidate province against the fixed boundary geometry; retain original labels.
new=cand[~cand.is_existing&cand.anchor_type.ne('gapfill_synthetic')].copy().reset_index(drop=True)
province_codes=sorted(comm.matinh.unique()); geoms=shapely.from_wkb(comm.geom_wkb.to_numpy())
polys=[shapely.union_all(geoms[comm.matinh.eq(code)]) for code in province_codes]
assert all(shapely.is_valid(p) for p in polys)
points=shapely.points(new.lng,new.lat)
members=np.array([shapely.covers(poly,points) for poly in polys]).T
resolutions=[]
for i,c in new.iterrows():
    matches=[province_codes[j] for j in np.flatnonzero(members[i])]
    resolved=matches[0] if len(matches)==1 else None
    status='CONFIRMED' if resolved==c.admin_l1_code else 'RELABELLED_UNIQUE_POLYGON' if resolved else 'EXCLUDED_NO_POLYGON' if not matches else 'EXCLUDED_MULTIPLE_PROVINCES'
    resolutions.append({'candidate_id':c.candidate_id,'source_province_code':c.admin_l1_code,'resolved_province_code':resolved,'matched_provinces':';'.join(matches),'status':status,'selected':resolved is not None,'lat':c.lat,'lng':c.lng,'source_ref':c.source_ref})
resolution=pd.DataFrame(resolutions);csv('candidate_admin_resolution.csv',resolution)
csv('candidate_admin_exceptions.csv',resolution[resolution.status.ne('CONFIRMED')])
selected=new.merge(resolution[['candidate_id','resolved_province_code','status','selected']],on='candidate_id',validate='one_to_one')
selected=selected[selected.selected].sort_values('candidate_id').reset_index(drop=True)
assert selected.candidate_id.is_unique and selected.resolved_province_code.notna().all()
print('Candidate decisions:',resolution.status.value_counts().to_dict(),flush=True)

finite=np.isfinite(st.lat)&np.isfinite(st.lng)&st.lat.between(-90,90)&st.lng.between(-180,180)
foundation=st.is_operational&st.access.eq('PUBLIC')&st.is_primary&st.coord_resolved&st.vehicle_class.eq('CAR')&finite
suspect=st.quality_flags.map(lambda x:'DUP_COORD_SUSPECT' in x)
masks={'OPERATIONAL_CLEAN':foundation&st.op_status.eq('OPERATIONAL')&~suspect,'INSTALLED_CLEAN':foundation&st.op_status.isin(['OPERATIONAL','MAINTENANCE'])&~suspect,'OPERATIONAL_WITH_SUSPECT':foundation&st.op_status.eq('OPERATIONAL')}
flags=st[['station_id','station_code','admin_l1_code','op_status','lat','lng']].copy()
flags['foundation']=foundation
for label,mask in masks.items():flags[label]=mask
csv('station_selection.csv',flags)
xy=np.array([h3.cell_to_latlng(c) for c in known.h3_r8])
def distance(a,b):
    a=np.radians(a);b=np.radians(b);d=a-b
    v=np.sin(d[:,0]/2)**2+np.cos(a[:,0])*np.cos(b[:,0])*np.sin(d[:,1]/2)**2
    return 6371.0088*2*np.arcsin(np.sqrt(np.clip(v,0,1)))
def boxes(points):
    dy=5/110.;dx=5/(110.*np.cos(np.radians(points[:,0])))
    return shapely.box(points[:,1]-dx,points[:,0]-dy,points[:,1]+dx,points[:,0]+dy)
nearest={}; exact_checks=[]
for label,mask in masks.items():
    stations=st.loc[mask,['lat','lng']].to_numpy();tree=shapely.STRtree(shapely.points(stations[:,1],stations[:,0]))
    nd=np.full(len(known),np.inf)
    for offset in range(0,len(known),20000):
        chunk=xy[offset:offset+20000];left,right=tree.query(boxes(chunk))
        if len(left):np.minimum.at(nd,left+offset,distance(chunk[left],stations[right]))
    nearest[label]=nd
    # Compare all three radius decisions against all stations for 102 sampled cells.
    for cell in sorted(sample):
        idx=int(known.index[known.h3_r8.eq(cell)][0]); brute=float(distance(np.repeat(xy[idx:idx+1],len(stations),axis=0),stations).min())
        assert all((brute<=r)==(nd[idx]<=r) for r in (1,3,5))
        exact_checks.append({'baseline':label,'h3_r8':cell,'exact_nearest_km':brute,'indexed_nearest_within_search_km':float(nd[idx]) if np.isfinite(nd[idx]) else None})
    print('National baseline checked:',label,flush=True)
csv('indexed_distance_validation.csv',pd.DataFrame(exact_checks))
alloc=joined[joined['pop'].notna()].groupby(['h3_r8','matinh'],as_index=False).allocated_population.sum()
allocation_indices=known.reset_index()[['index','h3_r8']].merge(alloc,on='h3_r8',validate='one_to_many')
assert abs(alloc.allocated_population.sum()-known['pop'].sum())<1e-5
totals=alloc.groupby('matinh').allocated_population.sum()
coverage=[]
for label,nd in nearest.items():
    a=allocation_indices.copy();a['distance']=nd[a['index'].to_numpy()]
    for radius in (1,3,5):
        covered=a[a.distance<=radius].groupby('matinh').allocated_population.sum().reindex(province_codes,fill_value=0)
        national=float(known.loc[nd<=radius,'pop'].sum());assert abs(covered.sum()-national)<1e-5
        for code in province_codes:
            total=float(totals.get(code,0)); cp=float(covered.loc[code])
            coverage.append({'baseline':label,'radius_km':radius,'province_code':code,'known_population':total,'covered_population':cp,'uncovered_population':total-cp,'coverage_rate':cp/total if total else None})
cf=pd.DataFrame(coverage);csv('coverage_by_province.csv',cf)
national=cf.groupby(['baseline','radius_km'],as_index=False)[['known_population','covered_population','uncovered_population']].sum()
national['coverage_rate']=national.covered_population/national.known_population
csv('coverage_national.csv',national)
for _,g in cf.groupby(['baseline','province_code']):assert (np.diff(g.sort_values('radius_km').covered_population)>=-1e-6).all()
wide=cf.pivot(index=['province_code','radius_km'],columns='baseline',values='covered_population')
assert ((wide.INSTALLED_CLEAN-wide.OPERATIONAL_CLEAN)>=-1e-6).all()
assert ((wide.OPERATIONAL_WITH_SUSPECT-wide.OPERATIONAL_CLEAN)>=-1e-6).all()

cxy=selected[['lat','lng']].to_numpy();tree=shapely.STRtree(shapely.points(xy[:,1],xy[:,0]))
ci,pi=tree.query(boxes(cxy));dist=distance(cxy[ci],xy[pi]);valid=dist<=5
ci,pi,dist=ci[valid],pi[valid],dist[valid]
pairs=pd.DataFrame({'candidate_index':ci,'cell_index':pi,'h3_r8':known.h3_r8.to_numpy()[pi],'province_code':selected.resolved_province_code.to_numpy()[ci],'distance':dist})
pairs=pairs.merge(alloc,left_on=['h3_r8','province_code'],right_on=['h3_r8','matinh'],validate='many_to_one')
gains=[]
for label,nd in nearest.items():
    for radius in (1,3,5):
        p=pairs[pairs.distance<=radius].copy();p['gain']=np.where(nd[p.cell_index.to_numpy()]>radius,p.allocated_population,0.)
        ag=p.groupby('candidate_index').agg(reachable=('allocated_population','sum'),gain=('gain','sum'))
        for i,c in selected.iterrows():
            total=float(ag.loc[i,'reachable']) if i in ag.index else 0.;gain=float(ag.loc[i,'gain']) if i in ag.index else 0.
            gains.append({'baseline':label,'radius_km':radius,'candidate_id':c.candidate_id,'province_code':c.resolved_province_code,'reachable_population':total,'additional_population':gain,'overlap_population':total-gain})
gf=pd.DataFrame(gains);csv('candidate_gains.csv',gf)
comp=[]
for (label,radius,code),g in gf.groupby(['baseline','radius_km','province_code']):
    c=cf[(cf.baseline==label)&(cf.radius_km==radius)&(cf.province_code==code)].iloc[0]
    assert (g.additional_population>=0).all() and (g.additional_population<=c.uncovered_population+1e-6).all()
    b=g.sort_values(['reachable_population','candidate_id'],ascending=[False,True]).iloc[0]
    p=g.sort_values(['additional_population','candidate_id'],ascending=[False,True]).iloc[0]
    assert p.additional_population+1e-6>=b.additional_population
    for method,row in [('B0',None),('B1',b),('P',p)]:
        gain=0. if row is None else float(row.additional_population)
        comp.append({'baseline':label,'radius_km':radius,'province_code':code,'method':method,'selected_candidate':None if row is None else row.candidate_id,'known_population':c.known_population,'before_covered_population':c.covered_population,'additional_population':gain,'after_covered_population':c.covered_population+gain,'after_coverage_rate':(c.covered_population+gain)/c.known_population if c.known_population else None})
csv('baseline_method_comparison.csv',pd.DataFrame(comp))
prior=pd.read_csv(HERE/'results/step2/candidate_sensitivity.csv')
match=gf[gf.province_code.eq('48')].merge(prior,on=['baseline','radius_km','candidate_id'],suffixes=('_v2','_v1'),validate='one_to_one')
assert len(match)==819
dn_diff=float((match.additional_population_v2-match.additional_population_v1).abs().max());assert dn_diff<1e-6
profiles=[]
for code in province_codes:
    rows=joined[joined.matinh.eq(code)];m=missing_by_province[missing_by_province.matinh.eq(code)]
    road_missing=rows['pop'].notna()&~rows.h3_r8.isin(roads.h3_r8)
    profiles.append({'province_code':code,'province':str(comm.loc[comm.matinh.eq(code),'tentinh'].iloc[0]),'known_population':float(totals.get(code,0)),'known_cells':int(rows.loc[rows['pop'].notna(),'h3_r8'].nunique()),'missing_cells':int(m.h3_r8.nunique()),'missing_raster_classes':';'.join(sorted(m.classification.unique())),'selected_candidates':int(selected.resolved_province_code.eq(code).sum()),'population_without_road_record':float(rows.loc[road_missing,'allocated_population'].sum())})
csv('province_readiness_v2.csv',pd.DataFrame(profiles))
summary={'checked_at':datetime.now(timezone(timedelta(hours=7))).isoformat(),'decision_date':'2026-11-17','source_hashes_unchanged':True,'province_count':len(province_codes),'known_population_cells':len(known),'known_allocated_population':float(known['pop'].sum()),'missing_population_cells':len(missing),'missing_raster_classes':rf[rf.missing_record].classification.value_counts().to_dict(),'missing_valid_pixel_population_sum':float(rf.loc[rf.missing_record,'raster_sum'].sum()),'raster_known_sample_cells':len(sample),'raster_known_sample_max_difference':sample_diff,'candidate_resolution_counts':resolution.status.value_counts().to_dict(),'selected_candidates':len(selected),'station_counts':{label:int(mask.sum()) for label,mask in masks.items()},'coverage_rows':len(cf),'candidate_gain_rows':len(gf),'method_comparison_rows':len(comp),'province_population_sum_matches_national':True,'national_coverage_sum_checks_passed':True,'radius_monotonicity_passed':True,'baseline_superset_monotonicity_passed':True,'indexed_radius_checks':len(exact_checks)*3,'danang_prior_rows_compared':len(match),'danang_max_gain_difference':dn_diff,'telemetry_evidence_reused':'results/step2/decision_checks.json + telemetry_station_profile.csv; input archive and canonical hashes unchanged; 900-second rule unchanged','runtime_seconds':time.perf_counter()-start}
dump('national_validation.json',summary)
lineage=[]
for f in sorted(OUT.glob('*')):
    if f.is_file() and f.name!='evidence_manifest.json':lineage.append({'path':str(f.relative_to(HERE)), 'bytes':f.stat().st_size,'sha256':sha(f)})
for rel in ['finalize_national_sources.py','results/step2/decision_checks.json','results/step2/telemetry_station_profile.csv','results/step2/source_columns.csv']:
    f=HERE/rel;lineage.append({'path':rel,'bytes':f.stat().st_size,'sha256':sha(f)})
dump('evidence_manifest.json',lineage)
print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
