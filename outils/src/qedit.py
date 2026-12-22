# Envoie une image à ComfyUI (Qwen-Image-Edit-2511 + Lightning 4 étapes) avec une consigne, et récupère le résultat.
# Usage : qedit.py entrée.png sortie.png "consigne" [graine]
# L'image (transparente) est posée sur un fond, agrandie à ~1 mégapixel, puis le résultat est ramené à la taille d'origine.
import sys, json, time, uuid, io, urllib.request, urllib.parse
from PIL import Image
SRV = 'http://127.0.0.1:8188'

def _post(path, data, ctype):
    r = urllib.request.Request(SRV + path, data=data, headers={'Content-Type': ctype})
    return json.loads(urllib.request.urlopen(r).read())

def televerser(img, nom):
    b = io.BytesIO(); img.save(b, 'PNG'); bd = uuid.uuid4().hex
    corps = (f'--{bd}\r\nContent-Disposition: form-data; name="image"; filename="{nom}"\r\nContent-Type: image/png\r\n\r\n').encode() + b.getvalue() + \
            (f'\r\n--{bd}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{bd}--\r\n').encode()
    return _post('/upload/image', corps, f'multipart/form-data; boundary={bd}')['name']

def graphe(nom_img, consigne, graine, mp):
    return {
        '1': {'class_type': 'UnetLoaderGGUF', 'inputs': {'unet_name': 'qwen-image-edit-2511-Q4_K_M.gguf'}},
        '2': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['1', 0], 'lora_name': 'Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors', 'strength_model': 1.0}},
        '3': {'class_type': 'ModelSamplingAuraFlow', 'inputs': {'model': ['2', 0], 'shift': 3.1}},
        '4': {'class_type': 'CFGNorm', 'inputs': {'model': ['3', 0], 'strength': 1.0}},
        '5': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'qwen_2.5_vl_7b_fp8_scaled.safetensors', 'type': 'qwen_image'}},
        '6': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'qwen_image_vae.safetensors'}},
        '7': {'class_type': 'LoadImage', 'inputs': {'image': nom_img}},
        '8': {'class_type': 'ImageScaleToTotalPixels', 'inputs': {'image': ['7', 0], 'upscale_method': 'lanczos', 'megapixels': mp, 'resolution_steps': 16}},
        '9': {'class_type': 'TextEncodeQwenImageEditPlus', 'inputs': {'clip': ['5', 0], 'prompt': consigne, 'vae': ['6', 0], 'image1': ['8', 0]}},
        '10': {'class_type': 'TextEncodeQwenImageEditPlus', 'inputs': {'clip': ['5', 0], 'prompt': '', 'vae': ['6', 0], 'image1': ['8', 0]}},
        '15': {'class_type': 'FluxKontextMultiReferenceLatentMethod', 'inputs': {'conditioning': ['9', 0], 'reference_latents_method': 'index_timestep_zero'}},
        '16': {'class_type': 'FluxKontextMultiReferenceLatentMethod', 'inputs': {'conditioning': ['10', 0], 'reference_latents_method': 'index_timestep_zero'}},
        '11': {'class_type': 'VAEEncode', 'inputs': {'pixels': ['8', 0], 'vae': ['6', 0]}},
        '12': {'class_type': 'KSampler', 'inputs': {'model': ['4', 0], 'seed': graine, 'steps': 4, 'cfg': 1.0, 'sampler_name': 'euler', 'scheduler': 'simple',
                                                    'positive': ['15', 0], 'negative': ['16', 0], 'latent_image': ['11', 0], 'denoise': 1.0}},
        '13': {'class_type': 'VAEDecode', 'inputs': {'samples': ['12', 0], 'vae': ['6', 0]}},
        '14': {'class_type': 'SaveImage', 'inputs': {'images': ['13', 0], 'filename_prefix': 'qedit'}},
    }

def editer(src, consigne, graine=1, fond=(0, 0, 0), mp=1.0):
    im = Image.open(src).convert('RGBA')
    bg = Image.new('RGBA', im.size, fond + (255,)); bg.alpha_composite(im)
    nom = televerser(bg.convert('RGB'), 'qe_' + uuid.uuid4().hex[:8] + '.png')
    pid = _post('/prompt', json.dumps({'prompt': graphe(nom, consigne, graine, mp)}).encode(), 'application/json')['prompt_id']
    while True:
        h = json.loads(urllib.request.urlopen(f'{SRV}/history/{pid}').read())
        if pid in h:
            st = h[pid].get('status', {})
            if st.get('status_str') == 'error': raise RuntimeError(json.dumps(st)[:2000])
            o = h[pid]['outputs']['14']['images'][0]
            q = urllib.parse.urlencode({'filename': o['filename'], 'subfolder': o['subfolder'], 'type': o['type']})
            return im, Image.open(io.BytesIO(urllib.request.urlopen(f'{SRV}/view?{q}').read())).convert('RGB')
        time.sleep(1)

if __name__ == '__main__':
    src, dst, consigne = sys.argv[1:4]
    graine = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    t = time.time(); im, res = editer(src, consigne, graine)
    res.save(dst.replace('.png', '_brut.png'))
    out = res.resize(im.size, Image.LANCZOS).convert('RGBA'); out.putalpha(im.getchannel('A'))
    out.save(dst); print('ok', round(time.time() - t, 1), 's', res.size)
