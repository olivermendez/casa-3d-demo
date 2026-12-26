import urllib.request as u, json, os, concurrent.futures as c
H={'User-Agent':'house-demo/1.0'}
def get(url): return u.urlopen(u.Request(url,headers=H)).read()
def save(url,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p): open(p,'wb').write(get(url))
def files(n): return json.loads(get('https://api.polyhaven.com/files/'+n))
def model(n):
    g=files(n)['gltf']['1k']['gltf']; save(g['url'],f'assets/m/{n}/{n}.gltf')
    for k,v in g['include'].items(): save(v['url'],f'assets/m/{n}/{k}')
def tex(n):
    f=files(n)
    for k,o in(('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')): save(f[k]['1k']['jpg']['url'],f'assets/t/{n}_{o}.jpg')
def hdr(n):
    f=files(n); save(f['hdri']['2k']['hdr']['url'],f'assets/h/{n}.hdr'); save(f['tonemapped']['url'],f'assets/h/{n}.jpg')
J=[(model,n) for n in "modern_arm_chair_01 mid_century_lounge_chair modern_coffee_table_01 modern_ceiling_lamp_01 potted_plant_01 potted_plant_02 potted_plant_04 pachira_aquatica_01 calathea_orbifolia_01 fern_02 anthurium_botany_01 side_table_01 modern_wooden_cabinet ceramic_vase_01 outdoor_table_chair_set_01 ceiling_fan jacaranda_tree wooden_bowl_01".split()]
J+=[(tex,n) for n in "white_oak_veneer teak_veneer walnut_veneer laminate_floor_02 long_white_tiles clean_asphalt leafy_grass rough_linen white_stucco wood_floor_deck".split()]
J+=[(hdr,n) for n in "kloofendal_48d_partly_cloudy_puresky qwantani_dusk_2_puresky belfast_sunset_puresky qwantani_night_puresky".split()]
def r(j):
    try:j[0](j[1])
    except Exception as e:print(j[1],repr(e))
list(c.ThreadPoolExecutor(10).map(r,J))
