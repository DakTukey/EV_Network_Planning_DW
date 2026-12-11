"""Read-only source audit and small geographic feasibility run; no database writes."""
from pathlib import Path
import sys, json, hashlib, platform
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tmp/hf_audit_libs'))
import pandas as pd
import numpy as np
import pyarrow.dataset as ds
import pyarrow.parquet as pq
import h3
import shapely

SRC = ROOT / 'vgreen-charging-siting-data'
OUT = Path(__file__).resolve().parents[1] / '03_Profile/results'
OUT.mkdir(parents=True, exist_ok=True)
paths = {
    'stations': 'interim/canonical/stations',
    'population': 'interim/worldpop/worldpop_pop_2025_h3.parquet',
    'communes': 'interim/vnsdi/communes.parquet',
    'bridge': 'interim/admin/cell_commune.parquet',
    'roads': 'interim/osm/osm_roads_h3.parquet',
    'candidates': 'processed/candidate_sites.parquet',
    'demand': 'interim/demand/demand_h3.parquet',
    'buildable': 'interim/landuse/buildable_h3.parquet',
}
tables, manifest, profiles = {}, [], {}
for name, rel in paths.items():
    p = SRC / rel
    files = sorted(p.rglob('*.parquet')) if p.is_dir() else [p]
    for f in files:
        manifest.append({'path': f.relative_to(SRC).as_posix(), 'bytes': f.stat().st_size,
                         'sha256': hashlib.sha256(f.read_bytes()).hexdigest()})
    table = ds.dataset(p, format='parquet', partitioning='hive').to_table() if p.is_dir() else pq.ParquetFile(p).read()
    df = table.to_pandas()
    tables[name] = df
    profiles[name] = {'path': rel, 'rows': len(df), 'columns': list(df.columns),
                      'nulls': {c: int(n) for c, n in df.isna().sum().items()},
                      'schema': str(table.schema.remove_metadata())}
    print(name, len(df), 'rows', flush=True)

st, pop, comm, bridge, roads, cand, dem, build = [tables[k] for k in paths]
def counts(s):
    return {str(k): int(v) for k, v in s.value_counts(dropna=False).items()}
def finite_coords(df):
    return np.isfinite(df.lat) & np.isfinite(df.lng) & df.lat.between(-90,90) & df.lng.between(-180,180)
def valid_h3(s):
    return s.map(lambda v: isinstance(v,str) and h3.is_valid_cell(v) and h3.get_resolution(v)==8)
def serial(v):
    if isinstance(v, np.generic): return v.item()
    raise TypeError(type(v).__name__)

supply_mask = st.is_operational & st.access.eq('PUBLIC') & st.is_primary & st.coord_resolved
supply = st[supply_mask]
cars = supply[supply.vehicle_class.eq('CAR') & finite_coords(supply)]
suspect = cars.quality_flags.map(lambda x: 'DUP_COORD_SUSPECT' in x)
baseline = cars[cars.op_status.eq('OPERATIONAL') & ~suspect]
geo = shapely.from_wkb(comm.geom_wkb.to_numpy())
w_sum = bridge.groupby('h3_r8').w.sum()
pop_bridge = pop.merge(bridge, on='h3_r8', how='left', validate='one_to_many')
pop_bridge = pop_bridge.merge(comm[['maxa','matinh','tentinh']], left_on='commune_code', right_on='maxa', how='left', validate='many_to_one')
pop_bridge['allocated_population'] = pop_bridge['pop'] * pop_bridge.w
unlinked = pop[~pop.h3_r8.isin(bridge.h3_r8)]
pop_demand = pop.merge(dem[['h3_r8','pop_2025']], on='h3_r8', how='inner', validate='one_to_one')
road_length_columns = [c for c in roads if c.startswith('m_')]
roads['length_from_classes_m'] = roads[road_length_columns].sum(axis=1, min_count=1)
new = cand[~cand.is_existing].copy()
new['synthetic'] = new.anchor_type.eq('gapfill_synthetic')
new_context = new.merge(build[['h3_r8','buildable','access_tier']], on='h3_r8', how='left', validate='many_to_one')

result = {
 'checked_at': datetime.now(timezone(timedelta(hours=7))).isoformat(),
 'runtime': {'python': platform.python_version(), 'pandas':pd.__version__, 'numpy':np.__version__, 'h3':h3.__version__},
 'stations': {'rows':len(st), 'duplicate_id':int(st.station_id.duplicated().sum()),
    'source_supply':len(supply), 'car_supply_finite_coordinates':len(cars),
    'car_status':counts(cars.op_status), 'car_suspect_coordinate_flag':int(suspect.sum()),
    'pilot_baseline_operational_car_without_suspect':len(baseline),
    'car_missing_admin':int((~cars.commune_code.isin(comm.maxa)).sum()),
    'car_provinces':int(cars.admin_l1_code.nunique()), 'pilot_baseline_provinces':int(baseline.admin_l1_code.nunique()),
    'invalid_car_h3':int((~valid_h3(cars.h3_r8)).sum()),
    'car_coordinate_h3_mismatches':sum(h3.latlng_to_cell(r.lat,r.lng,8)!=r.h3_r8 for r in cars.itertuples())},
 'population': {'rows':len(pop),'duplicate_h3':int(pop.h3_r8.duplicated().sum()),
    'null_pop':int(pop['pop'].isna().sum()), 'nonfinite_pop':int((~np.isfinite(pop['pop'])).sum()),
    'negative_pop':int(pop['pop'].lt(0).sum()),'invalid_h3':int((~valid_h3(pop.h3_r8)).sum()),
    'total':float(pop['pop'].sum()), 'cells_without_bridge':len(unlinked),
    'population_without_bridge':float(unlinked['pop'].sum()),
    'population_allocated_to_admin':float(pop_bridge.loc[pop_bridge.matinh.notna(),'allocated_population'].sum()),
    'cells_outside_demand':int((~pop.h3_r8.isin(dem.h3_r8)).sum()),
    'population_outside_demand':float(pop.loc[~pop.h3_r8.isin(dem.h3_r8),'pop'].sum()),
    'max_difference_from_demand_on_shared_cells':float((pop_demand['pop']-pop_demand.pop_2025).abs().max()),
    'bridge_cells_without_population_record':len(set(bridge.h3_r8)-set(pop.h3_r8))},
 'administration': {'communes':len(comm),'provinces':int(comm.matinh.nunique()),
    'duplicate_commune':int(comm.maxa.duplicated().sum()),'invalid_geometry':int((~shapely.is_valid(geo)).sum()),
    'empty_geometry':int(shapely.is_empty(geo).sum()),'bridge_rows':len(bridge),
    'duplicate_bridge_pairs':int(bridge.duplicated(['h3_r8','commune_code']).sum()),
    'unknown_bridge_commune':int((~bridge.commune_code.isin(comm.maxa)).sum()),
    'invalid_weights':int((~np.isfinite(bridge.w)|~bridge.w.between(0,1)).sum()),
    'max_weight_sum_drift':float((w_sum-1).abs().max()),
    'communes_without_bridge':comm.loc[~comm.maxa.isin(bridge.commune_code),['maxa','tenxa','tentinh']].to_dict('records')},
 'roads': {'rows':len(roads),'duplicate_h3':int(roads.h3_r8.duplicated().sum()),
    'length_columns':road_length_columns,'negative_length_entries':int(roads[road_length_columns].lt(0).sum().sum()),
    'population_cells_with_road_record':int(pop.h3_r8.isin(roads.h3_r8).sum()),
    'population_without_road_record':float(pop.loc[~pop.h3_r8.isin(roads.h3_r8),'pop'].sum()),
    'note':'Missing road rows are not proof of no road. Aggregated H3 roads do not establish routing/travel time.'},
 'candidates': {'rows':len(cand),'duplicate_id':int(cand.candidate_id.duplicated().sum()),
    'existing':int(cand.is_existing.sum()), 'new':len(new), 'new_synthetic':int(new.synthetic.sum()),
    'new_non_synthetic':int((~new.synthetic).sum()),'new_anchor_types':counts(new.anchor_type),
    'new_invalid_coordinates':int((~finite_coords(new)).sum()),'new_duplicate_h3':int(new.h3_r8.duplicated().sum()),
    'new_invalid_h3':int((~valid_h3(new.h3_r8)).sum()),
    'new_h3_coordinate_mismatch':sum(h3.latlng_to_cell(r.lat,r.lng,8)!=r.h3_r8 for r in new.itertuples()),
    'new_unknown_province':int((~new.admin_l1_code.isin(comm.matinh)).sum()),
    'new_outside_demand':int((~new.h3_r8.isin(dem.h3_r8)).sum()),
    'new_buildable':counts(new_context.buildable),'new_road_access_tier':counts(new_context.access_tier)},
}
print('Full-table QA complete; starting province coverage pilot', flush=True)

province = comm[['matinh','tentinh']].drop_duplicates().set_index('matinh')
province['population_allocated_2025'] = pop_bridge.groupby('matinh').allocated_population.sum()
province['car_supply'] = cars.groupby('admin_l1_code').size()
province['pilot_baseline'] = baseline.groupby('admin_l1_code').size()
province['new_candidates'] = new.groupby('admin_l1_code').size()
province['non_synthetic_candidates'] = new.loc[~new.synthetic].groupby('admin_l1_code').size()
province.to_csv(OUT/'province_readiness.csv',encoding='utf-8-sig')

# Feasibility only: one AOI, centroid approximation, spherical great-circle distances.
# Nationwide eligible stations are retained, so no artificial province-border gaps.
aoi_code='48'
aoi_rows=pop_bridge[pop_bridge.matinh.eq(aoi_code)]
aoi_pop=aoi_rows.groupby('h3_r8').allocated_population.sum()
cells=list(aoi_pop.index)
xy=np.radians(np.array([h3.cell_to_latlng(c) for c in cells]))
station_xy=np.radians(baseline[['lat','lng']].to_numpy())
def distances(a,b):
    dlat=a[:,None,0]-b[None,:,0]; dlon=a[:,None,1]-b[None,:,1]
    h=np.sin(dlat/2)**2+np.cos(a[:,None,0])*np.cos(b[None,:,0])*np.sin(dlon/2)**2
    return 6371.0088*2*np.arcsin(np.sqrt(np.clip(h,0,1)))
nearest=np.concatenate([distances(xy[i:i+128],station_xy).min(axis=1) for i in range(0,len(xy),128)])
pilot_cand=new[new.admin_l1_code.eq(aoi_code) & ~new.synthetic].sort_values('candidate_id')
assert len(pilot_cand)>=2, 'Insufficient non-synthetic pilot candidates'
candidate_dist=distances(xy,np.radians(pilot_cand[['lat','lng']].to_numpy()))
weights=aoi_pop.to_numpy()
rows=[]; baseline_rows=[]
for radius in (1,3,5):
    covered=nearest<=radius
    total=float(weights.sum()); covered_pop=float(weights[covered].sum())
    baseline_rows.append({'radius_km':radius,'population':total,'covered':covered_pop,'coverage_rate':covered_pop/total})
    for j,c in enumerate(pilot_cand.itertuples()):
        reachable=candidate_dist[:,j]<=radius
        gain=float(weights[reachable & ~covered].sum()); overlap=float(weights[reachable & covered].sum())
        assert -1e-7<=gain<=total-covered_pop+1e-7
        assert abs(gain+overlap-float(weights[reachable].sum()))<1e-6
        rows.append({'candidate_id':c.candidate_id,'anchor_type':c.anchor_type,'radius_km':radius,
                     'additional_population':gain,'overlap_population':overlap,'after_coverage_rate':(covered_pop+gain)/total})
assert all(baseline_rows[i]['covered']<=baseline_rows[i+1]['covered'] for i in range(2))
pd.DataFrame(rows).to_csv(OUT/'pilot_candidate_comparison.csv',index=False,encoding='utf-8-sig')
result['pilot']={'aoi_code':aoi_code,'aoi_name':str(province.loc[aoi_code,'tentinh']),
 'known_population_cells':len(cells),'baseline_station_count_nationwide':len(baseline),
 'candidate_count':len(pilot_cand),'baseline':baseline_rows,
 'aoi_bridge_cells_without_population_record':len(set(bridge.loc[bridge.commune_code.isin(comm.loc[comm.matinh.eq(aoi_code),'maxa']),'h3_r8'])-set(pop.h3_r8)),
 'note':'Feasibility test, not final siting recommendation or validation of physical access. Population denominator only includes matched 2025 records; absent cells need raster verification. All non-synthetic new candidates carrying this province label in the source; no physical site validation.'}
(OUT/'source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'table_profiles.json').write_text(json.dumps(profiles,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'sufficiency_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=serial),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2,default=serial))
