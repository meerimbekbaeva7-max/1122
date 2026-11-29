"""Photo-real versions of our own 3D project renders (img2img keeps the house geometry). usage: img2img.py name strength [seed]"""
import sys, torch, time
from PIL import Image, ImageFilter, ImageEnhance
from diffusers import StableDiffusionImg2ImgPipeline, LCMScheduler, AutoencoderKL
torch.set_num_threads(4)
pipe = StableDiffusionImg2ImgPipeline.from_pretrained("SG161222/Realistic_Vision_V5.1_noVAE", torch_dtype=torch.float32, safety_checker=None, requires_safety_checker=False)
pipe.vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse", torch_dtype=torch.float32)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5", weight_name="pytorch_lora_weights.safetensors"); pipe.fuse_lora()
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
Q = ", real estate photography, photorealistic, DSLR photo, natural light, realistic materials and textures, realistic trees and lawn, sharp focus, high detail"
P = {
 "house75_facade": "photo of a modern single-storey house with light natural larch wood vertical board facade, dark graphite standing seam metal hip roof, covered wooden veranda with timber posts, large panoramic windows with black frames, green lawn, mountains in the background, soft daylight",
 "barnhouse_facade": "photo of a modern barnhouse with glossy honey pine horizontal wooden board facade, steep dark graphite metal gable roof, tall gable windows following the roof, large ground floor windows, wooden terrace, green lawn, summer day",
 "barnhouse_night": "photo of a modern barnhouse at dusk, glossy honey pine horizontal wooden board facade glowing in warm light, steep dark metal gable roof, string light bulbs under the roof overhang, tall gable windows with curtains lit from inside, wooden terrace, blue hour sky",
 "house100_facade": "photo of a single-storey house with brown clinker brick facade, light brown metal tile hip roof, small entrance porch with wooden posts and concrete steps, stone plinth, large windows, green lawn, sunny day",
 "house150_facade": "photo of a modern hi-tech single-storey house with red clinker brick facade, flat roof with large overhang, floor to ceiling panoramic windows, wooden soffit, black window frames, green lawn, summer day",
 "house150_night": "photo of a modern hi-tech single-storey red brick house at dusk, flat roof with LED strip light, panoramic windows glowing with warm interior light, terrace, blue hour sky",
 "frame3d_facade": "photo of a modern two-storey cube cottage with honey wood plank facade and black steel frame trims, flat roof with wooden soffit, glass balcony on the side, panoramic windows, mountains in the background, sunny day",
}
NEG = "cartoon, 3d render, cgi, video game, plastic, toy, lowres, blurry, text, watermark, deformed, distorted windows, people, oversaturated"
names = sys.argv[1].split(','); st = float(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 7
for name in names:
    src = Image.open(f"/home/user/1122/catalog/img/{name}.jpg").convert("RGB").resize((1152, 768), Image.LANCZOS)
    t0 = time.time()
    out = pipe(P[name] + Q, image=src, negative_prompt=NEG, strength=st, num_inference_steps=int(round(6 / st)), guidance_scale=1.6, generator=torch.Generator().manual_seed(seed)).images[0]
    big = out.resize((2880, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.2, percent=60, threshold=2))
    big = ImageEnhance.Contrast(big).enhance(1.04)
    big.save(f"/home/user/1122/catalog/real/{name}_s{int(st*100)}.jpg", quality=93); print("saved", name, st, round(time.time() - t0, 1), "s", flush=True)
