"""Materials in a square dark metal tray + dump trucks, 3D product render style (as on the reference screenshot)."""
import torch, time, sys
from diffusers import StableDiffusionPipeline, LCMScheduler, AutoencoderKL
torch.set_num_threads(4)
pipe = StableDiffusionPipeline.from_pretrained("SG161222/Realistic_Vision_V5.1_noVAE", torch_dtype=torch.float32, safety_checker=None, requires_safety_checker=False)
pipe.vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse", torch_dtype=torch.float32)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5", weight_name="pytorch_lora_weights.safetensors"); pipe.fuse_lora()
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
T = ", in a square shallow dark grey metal tray, isometric view from above at 45 degrees, centered, pure white background, 3d product render, soft studio light, soft shadow, high detail"
K = ", 3d render, three quarter side view, isolated on pure white background, centered, studio light, soft shadow, high detail, realistic"
P = {"t_sheb": "heap of grey crushed granite stone gravel" + T, "t_pesok": "heap of golden yellow fine sand" + T,
     "t_otsev": "heap of light grey stone screenings, fine crushed stone and dust" + T, "t_pgs": "heap of sand mixed with round river pebbles" + T,
     "t_grunt": "heap of dark brown fertile soil" + T, "t_glina": "heap of orange red wet clay lumps" + T,
     "t_vyvoz": "heap of construction rubble, broken bricks and concrete pieces" + T,
     "k_mini": "small yellow dump truck GAZ, light tipper truck" + K, "k_t10": "grey medium dump truck tipper" + K,
     "k_t15": "red KAMAZ dump truck tipper" + K, "k_t25": "large grey heavy dump truck with long body, Howo" + K}
NEG = "text, watermark, logo, people, hands, background scenery, ground, horizon, multiple objects, lowres, blurry, deformed"
ids = sys.argv[1:] or list(P)
for k in ids:
    t0 = time.time(); im = pipe(P[k], negative_prompt=NEG, num_inference_steps=6, guidance_scale=1.6, width=512, height=512, generator=torch.Generator().manual_seed(21)).images[0]
    im.save(f"{k}.png"); print("saved", k, round(time.time() - t0, 1), flush=True)
