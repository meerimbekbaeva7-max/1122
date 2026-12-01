"""3D-looking product shots of bulk materials (Realistic Vision 5.1 + LCM, CPU)."""
import torch, time
from diffusers import StableDiffusionPipeline, LCMScheduler, AutoencoderKL
torch.set_num_threads(4)
pipe = StableDiffusionPipeline.from_pretrained("SG161222/Realistic_Vision_V5.1_noVAE", torch_dtype=torch.float32, safety_checker=None, requires_safety_checker=False)
pipe.vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse", torch_dtype=torch.float32)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5", weight_name="pytorch_lora_weights.safetensors"); pipe.fuse_lora()
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
Q = ", single small pile heap in the center, isolated on pure white background, studio product photo, soft shadow, 3d render style, high detail, sharp focus"
P = {"sheb": "pile of grey crushed stone gravel, angular granite pieces",
     "pesok": "pile of golden yellow construction sand",
     "otsev": "pile of light grey stone screenings fine crushed stone dust",
     "pgs": "heap of river gravel mixed with sand, many round grey and brown pebbles visible",
     "grunt": "pile of dark brown fertile soil earth",
     "glina": "pile of orange red clay lumps",
     "vyvoz": "messy heap of construction rubble, broken red bricks, concrete chunks and dust"}
NEG = "text, watermark, people, truck, hands, multiple piles, landscape, ground, horizon, lowres, blurry"
for k, p in [(k, P[k]) for k in ("pgs", "vyvoz")]:
    t0 = time.time(); im = pipe(p + Q, negative_prompt=NEG, num_inference_steps=6, guidance_scale=1.6, width=512, height=512, generator=torch.Generator().manual_seed(5)).images[0]
    im.save(f"{k}.png"); print("saved", k, round(time.time() - t0, 1), flush=True)
