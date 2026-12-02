"""Photo-real background plate (sky + Alay mountains) for the 3D SIP build. usage: gen_plate.py seed1,seed2"""
import sys, torch, time
from diffusers import StableDiffusionPipeline, LCMScheduler, AutoencoderKL
torch.set_num_threads(4)
pipe = StableDiffusionPipeline.from_pretrained("SG161222/Realistic_Vision_V5.1_noVAE", torch_dtype=torch.float32, safety_checker=None, requires_safety_checker=False)
pipe.vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse", torch_dtype=torch.float32)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5", weight_name="pytorch_lora_weights.safetensors"); pipe.fuse_lora()
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
P = ("panoramic landscape photo of Alay valley in Kyrgyzstan, flat green alpine meadow, distant snow-capped Pamir mountain range on the horizon, "
     "brown rocky mountain slopes, deep blue sky with a few soft white clouds, late afternoon golden sunlight, light haze, national geographic photo, 24mm lens, sharp, high detail")
NEG = "house, building, road, people, animals, text, watermark, cartoon, painting, illustration, cgi, 3d render, blurry, lowres, oversaturated, frame, border"
for sd in map(int, sys.argv[1].split(',')):
    t0 = time.time()
    im = pipe(P, negative_prompt=NEG, width=1536, height=640, num_inference_steps=7, guidance_scale=1.6, generator=torch.Generator().manual_seed(sd)).images[0]
    im.save(f"/home/user/1122/reel_sip_glass/sip3d/plate/plate_{sd}.png"); print("saved", sd, round(time.time() - t0), "s", flush=True)
