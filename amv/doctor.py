"""python -m amv doctor: is this container ready to make an AMV?"""
import os, shutil, importlib, glob

MODELS = '/opt/amv/models'
FONTS = ['Anton-Regular.ttf', 'SpecialElite-Regular.ttf', 'DelaGothicOne-Regular.ttf', 'SpaceMono-Bold.ttf',
         'ShipporiMinchoB1-ExtraBold.ttf', 'Unbounded-Variable.ttf', 'InstrumentSerif-Italic.ttf', 'Rajdhani-Bold.ttf']


def main(argv=()):
    ok = True
    def line(good, what, hint=''):
        nonlocal ok; ok &= bool(good)
        print(f"{'OK  ' if good else 'MISS'} {what}" + ('' if good else f'   -> {hint}'))
    line(shutil.which('ffmpeg'), 'ffmpeg', 'apt-get install -y ffmpeg')
    for m in ('torch', 'torchaudio', 'librosa', 'soundfile', 'demucs', 'whisper', 'cv2', 'onnxruntime', 'yaml',
              'matplotlib', 'audio_separator', 'df'):
        try: importlib.import_module(m); line(True, f'python: {m}')
        except Exception as e: line(False, f'python: {m} ({type(e).__name__})', 'bash scripts/setup_env.sh')
    hub = os.path.expanduser('~/.cache/torch/hub/checkpoints')
    hf = os.path.expanduser('~/.cache/huggingface/hub')   # demucs >= 4.1 pulls weights from Hugging Face
    line(glob.glob(f'{hf}/models--adefossez--HTDemucs/snapshots/*/*') or glob.glob(f'{hub}/955717e8-*.th'),
         'demucs htdemucs weights', 'bash scripts/setup_env.sh')
    line(glob.glob(f'{hf}/models--adefossez--HTDemucs-ft/snapshots/*/*') or len(glob.glob(f'{hub}/*.th')) >= 5,
         'demucs htdemucs_ft weights', 'bash scripts/setup_env.sh')
    line(os.path.exists(os.path.expanduser('~/.cache/whisper/small.en.pt')), 'whisper small.en', 'bash scripts/setup_env.sh')
    line(glob.glob(f'{hub}/model.pt') or glob.glob(os.path.expanduser('~/.cache/torch/hub/torchaudio/models/*')),
         'MMS_FA alignment model', 'bash scripts/setup_env.sh')
    line(os.path.exists(os.path.expanduser('~/.cache/DeepFilterNet/DeepFilterNet3')), 'DeepFilterNet3 model', 'bash scripts/setup_env.sh')
    line(os.path.exists(f'{MODELS}/model_bs_roformer_ep_317_sdr_12.9755.ckpt'), 'BS-RoFormer model', 'bash scripts/setup_env.sh')
    miss = [f for f in FONTS if not os.path.exists(f'/opt/amv/fonts/{f}')]
    line(not miss, 'fonts in /opt/amv/fonts', f'missing {miss}: bash scripts/setup_env.sh')
    print('READY' if ok else 'NOT READY')
    return ok


if __name__ == '__main__':
    main()
