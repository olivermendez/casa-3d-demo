import urllib.request as u, io, concurrent.futures as c, sys
from PIL import Image, ImageDraw
N="sofa_02 sofa_03 mid_century_lounge_chair modern_arm_chair_01 modern_coffee_table_01 modern_coffee_table_02 dining_chair_02 dining_table modern_ceiling_lamp_01 potted_plant_01 potted_plant_02 potted_plant_04 pachira_aquatica_01 calathea_orbifolia_01 side_table_01 metal_stool_02 bar_chair_round_01 modern_wooden_cabinet ceramic_vase_01 outdoor_table_chair_set_01 planter_box_01 shrub_03 shrub_02 shrub_04 throw_pillows_01 ceiling_fan decorative_book_set_01 fern_02 jacaranda_tree side_table_tall_01 wooden_bowl_01 gallinera_chair anthurium_botany_01 shrub_sorrel_01 round_wooden_table_01 classic_laptop white_oak_veneer teak_veneer walnut_veneer wood_floor_deck long_white_tiles large_floor_tiles_02 marble_01 terrazzo_tiles laminate_floor_02 grass_ground leafy_grass clean_asphalt concrete_pavers_02 rough_linen wool_boucle beige_wall_001 white_stucco grey_cartago_01 exterior_wall_cladding_03 mixed_stone_tiles".split()
def g(n):
    try: return Image.open(io.BytesIO(u.urlopen(u.Request(f"https://cdn.polyhaven.com/asset_img/thumbs/{n}.png?width=180&height=180",headers={'User-Agent':'house-demo/1.0'})).read())).convert('RGBA')
    except Exception as e: print(n,e)
im=list(c.ThreadPoolExecutor(12).map(g,N))
S=Image.new('RGB',(1500,1200),'white');d=ImageDraw.Draw(S)
for i,(n,x) in enumerate(zip(N,im)):
    p=(i%10*150,i//10*200)
    if x: x.thumbnail((145,175)); S.paste(x,p,x)
    d.text((p[0],p[1]+180),n[:24],fill='black')
S.save('assets/sheet.png')
