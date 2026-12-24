import pystac_client, odc.stac, numpy as np, json
from rutas import RES, REPORT
from PIL import Image
bbox = [-71.70, -33.90, -70.40, -33.30]
c = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
items = list(c.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime="2026-11-20/2026-12-23", query={"eo:cloud_cover": {"lt": 15}}).items())
print(len(items), sorted({i.properties['s2:mgrs_tile'] if 's2:mgrs_tile' in i.properties else i.id.split('_')[1] for i in items}))
ds = odc.stac.load(items, bands=["red", "green", "blue", "scl"], bbox=bbox, crs="EPSG:4326", resolution=0.0011, groupby="solar_day", chunks={})
ds = ds.compute()
scl = ds.scl
good = ~scl.isin([0, 3, 8, 9, 10, 11])
rgb = np.stack([ds[b].where(good).where(ds[b] > 0).median("time").values for b in ("red", "green", "blue")], -1) * 1e-4
rgb = np.nan_to_num(rgb, nan=0.08)
img = np.clip((rgb / 0.30) ** (1 / 1.6), 0, 1)
Image.fromarray((img * 255).astype(np.uint8)).save(REPORT / 'img' / 'base_cuenca.jpg', quality=82)
json.dump(dict(bbox=bbox, shape=img.shape[:2]), open(RES / 'modelo' / 'base_cuenca.json', 'w'))
print(img.shape)
