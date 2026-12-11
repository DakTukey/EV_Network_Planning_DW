"""Assess national feasibility without changing the approved scope or building DW."""
from pathlib import Path
import sys, json, time
from datetime import datetime, timezone, timedelta
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tmp/hf_audit_libs'))
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
import numpy as np
import h3, shapely
import pyarrow.dataset as ds
import pyarrow.parquet as pq
SRC=ROOT/'vgreen-charging-siting-data'
OUT=Path(__file__).parent/'results/scope_assessment'
OUT.mkdir(parents=True,exist_ok=True)
started=time.perf_counter()
def read(rel): return pq.ParquetFile(SRC/rel).read().to_pandas()
st=ds.dataset(SRC/'interim/canonical/stations',format='parquet',partitioning='hive').to_table().to_pandas()
pop=read('interim/worldpop/worldpop_pop_2025_h3.parquet')
comm=read('interim/vnsdi/communes.parquet')
br=read('interim/admin/cell_commune.parquet')
roads=read('interim/osm/osm_roads_h3.parquet')
cand=read('processed/candidate_sites.parquet')
foundation=st.is_operational&st.access.eq('PUBLIC')&st.is_primary&st.coord_resolved&st.vehicle_class.eq('CAR')&np.isfinite(st.lat)&np.isfinite(st.lng)&st.lat.between(-90,90)&st.lng.between(-180,180)
base=st[foundation&st.op_status.eq('OPERATIONAL')&~st.quality_flags.map(lambda x:'DUP_COORD_SUSPECT' in x)].copy()
new=cand[~cand.is_existing&cand.anchor_type.ne('gapfill_synthetic')].copy()
geom=shapely.from_wkb(comm.geom_wkb.to_numpy())
new['inside_labelled_province']=False
for code in comm.matinh.unique():
    poly=shapely.union_all(geom[comm.matinh.eq(code)])
    ix=new.admin_l1_code.eq(code)
    new.loc[ix,'inside_labelled_province']=shapely.covers(poly,shapely.points(new.loc[ix,'lng'],new.loc[ix,'lat']))
new.to_csv(OUT/'national_candidate_geometry.csv',index=False,encoding='utf-8-sig')
selected=new[new.inside_labelled_province].copy().reset_index(drop=True)
joined=br.merge(comm[['maxa','matinh','tentinh']],left_on='commune_code',right_on='maxa',validate='many_to_one').merge(pop,on='h3_r8',how='left',validate='many_to_one')
joined['allocated_population']=joined['pop']*joined.w
joined['unknown_population']=joined['pop'].isna()
joined['no_road_record']=~joined.h3_r8.isin(roads.h3_r8)
print('National joins and candidate geometry checked',flush=True)

known=pop[pop.h3_r8.isin(br.h3_r8)].copy().reset_index(drop=True)
cellxy=np.array([h3.cell_to_latlng(x) for x in known.h3_r8])
stationxy=base[['lat','lng']].to_numpy()
candidatexy=selected[['lat','lng']].to_numpy()
def great_circle(a,b):
    a=np.radians(a);b=np.radians(b)
    d=a-b;v=np.sin(d[:,0]/2)**2+np.cos(a[:,0])*np.cos(b[:,0])*np.sin(d[:,1]/2)**2
    return 6371.0088*2*np.arcsin(np.sqrt(np.clip(v,0,1)))
def boxes(xy):
    # Conservative search boxes wider than the max 5 km circle in Vietnam.
    dy=5/110.;dx=5/(110.*np.cos(np.radians(xy[:,0])))
    return shapely.box(xy[:,1]-dx,xy[:,0]-dy,xy[:,1]+dx,xy[:,0]+dy)
spatial_start=time.perf_counter()
station_tree=shapely.STRtree(shapely.points(stationxy[:,1],stationxy[:,0]))
nearest=np.full(len(known),np.inf);station_pairs=0
for offset in range(0,len(known),20000):
    chunk=cellxy[offset:offset+20000]
    left,right=station_tree.query(boxes(chunk));station_pairs+=len(left)
    if len(left): np.minimum.at(nearest,left+offset,great_circle(chunk[left],stationxy[right]))
known['distance_within_search_km']=nearest
for radius in (1,3,5): known[f'covered_{radius}']=nearest<=radius
alloc=joined[joined['pop'].notna()].merge(known[['h3_r8','covered_1','covered_3','covered_5']],on='h3_r8',validate='many_to_one')
province=[]
for code, rows in joined.groupby('matinh'):
    ar=alloc[alloc.matinh.eq(code)];total=float(ar.allocated_population.sum())
    unknown=int(rows.loc[rows.unknown_population,'h3_r8'].nunique()); cells=rows.h3_r8.nunique()
    item={'code':code,'province':str(rows.tentinh.iloc[0]),'car_stations':int((foundation&st.admin_l1_code.eq(code)).sum()),'baseline_stations':int(base.admin_l1_code.eq(code).sum()),'candidates':int(selected.admin_l1_code.eq(code).sum()),'known_cells':int(ar.h3_r8.nunique()),'unknown_cells':unknown,'unknown_share_of_bridge_cells':unknown/cells,'known_population':total,'population_in_cells_without_road_record':float(ar.loc[ar.no_road_record,'allocated_population'].sum())}
    for radius in (1,3,5):
        covered=float(ar.loc[ar[f'covered_{radius}'],'allocated_population'].sum())
        item[f'coverage_rate_{radius}km']=covered/total if total else None
    province.append(item)
coverage_seconds=time.perf_counter()-spatial_start
print('National coverage computed',round(coverage_seconds,2),'seconds',flush=True)

# Evaluate candidates against only population allocated to their own province.
# Station baseline remains national to avoid false border gaps.
cell_tree=shapely.STRtree(shapely.points(cellxy[:,1],cellxy[:,0]))
pair_c,pair_p=cell_tree.query(boxes(candidatexy))
dist=great_circle(candidatexy[pair_c],cellxy[pair_p])
keep=dist<=5
pair_c,pair_p,dist=pair_c[keep],pair_p[keep],dist[keep]
pairs=pd.DataFrame({'candidate_index':pair_c,'h3_r8':known.h3_r8.to_numpy()[pair_p],'distance_km':dist,'source_province':selected.admin_l1_code.to_numpy()[pair_c],'baseline_distance_km':nearest[pair_p]})
ap=alloc.groupby(['h3_r8','matinh'],as_index=False).allocated_population.sum()
pairs=pairs.merge(ap,left_on=['h3_r8','source_province'],right_on=['h3_r8','matinh'],how='inner',validate='many_to_one')
gains=[];comparisons=[]
for radius in (1,3,5):
    p=pairs[pairs.distance_km<=radius].copy()
    p['gain']=np.where(p.baseline_distance_km>radius,p.allocated_population,0.)
    aggregate=p.groupby('candidate_index').agg(reachable_population=('allocated_population','sum'),additional_population=('gain','sum'))
    for idx,c in selected.iterrows():
        g=aggregate.loc[idx] if idx in aggregate.index else None
        gains.append({'candidate_id':c.candidate_id,'province_code':c.admin_l1_code,'radius_km':radius,'reachable_population':float(g.reachable_population) if g is not None else 0.,'additional_population':float(g.additional_population) if g is not None else 0.})
gf=pd.DataFrame(gains)
for (code,radius),g in gf.groupby(['province_code','radius_km']):
    b=g.sort_values(['reachable_population','candidate_id'],ascending=[False,True]).iloc[0]
    p=g.sort_values(['additional_population','candidate_id'],ascending=[False,True]).iloc[0]
    assert p.additional_population+1e-7>=b.additional_population
    comparisons.append({'province_code':code,'radius_km':int(radius),'candidate_count':len(g),'positive_gain_candidates':int(g.additional_population.gt(0).sum()),'B1_candidate':b.candidate_id,'B1_gain':float(b.additional_population),'P_candidate':p.candidate_id,'P_gain':float(p.additional_population),'difference_gain':float(p.additional_population-b.additional_population)})
compare=pd.DataFrame(comparisons)
pf=pd.DataFrame(province)
pf=pf.merge(compare[compare.radius_km.eq(3)].drop(columns=['radius_km','candidate_count']),left_on='code',right_on='province_code',validate='one_to_one').drop(columns='province_code')
pf.to_csv(OUT/'province_scope_assessment.csv',index=False,encoding='utf-8-sig')
gf.to_csv(OUT/'national_candidate_gains.csv',index=False,encoding='utf-8-sig')
compare.to_csv(OUT/'baseline_comparison_by_province.csv',index=False,encoding='utf-8-sig')
# Independent agreement check against previously computed all-pairs Da Nang run.
prior=pd.read_csv(Path(__file__).parent/'results/step2/candidate_sensitivity.csv')
prior=prior[prior.baseline.eq('OPERATIONAL_CLEAN')]
match=gf[gf.province_code.eq('48')].merge(prior,on=['candidate_id','radius_km'],suffixes=('_indexed','_prior'),validate='one_to_one')
max_diff=float((match.additional_population_indexed-match.additional_population_prior).abs().max())
assert len(match)==273 and max_diff<1e-6
summary={'checked_at':datetime.now(timezone(timedelta(hours=7))).isoformat(),'provinces':len(pf),'known_population_cells_national':len(known),'baseline_stations_national':len(base),'non_synthetic_candidates':len(new),'candidates_inside_labelled_province':len(selected),'candidates_outside_labelled_province':int((~new.inside_labelled_province).sum()),'unique_bridge_cells_without_population':int(joined.loc[joined.unknown_population,'h3_r8'].nunique()),'province_unknown_cell_share_min':float(pf.unknown_share_of_bridge_cells.min()),'province_unknown_cell_share_max':float(pf.unknown_share_of_bridge_cells.max()),'min_candidates_per_province':int(pf.candidates.min()),'max_candidates_per_province':int(pf.candidates.max()),'provinces_with_positive_gain_candidates_3km':int(pf.positive_gain_candidates.gt(0).sum()),'provinces_with_P_strictly_better_than_B1_3km':int(pf.difference_gain.gt(1e-6).sum()),'provinces_with_same_P_and_B1_candidate_3km':int(pf.P_candidate.eq(pf.B1_candidate).sum()),'brute_force_station_pairs':len(known)*len(base),'indexed_station_pairs':station_pairs,'candidate_pairs_within_5km_before_province_clip':len(pair_c),'candidate_rows_exported':len(gf),'coverage_compute_seconds':coverage_seconds,'all_spatial_compute_seconds':time.perf_counter()-spatial_start,'total_script_seconds':time.perf_counter()-started,'danang_agreement_max_population_difference':max_diff,'limits':['National missing-population raster verification not performed here; only per-province missing-record diagnostics.','Coverage fractions refer only to known population allocated via source area weights.','Only main operational-clean baseline benchmarked nationally; installed/suspect sensitivity remains Da Nang evidence.','B1/P comparison is an explanatory check; P maximizes the same metric and is not proof of algorithmic novelty.','Runtime is for this in-memory computation on this machine, not a database/SSAS/Power BI benchmark.']}
(OUT/'scope_assessment.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
