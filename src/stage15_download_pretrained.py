"""
Stage 15: download the pre-trained forecasting models into the local project folder.

Run this in your Mac's own Terminal (not in Claude), from the project folder:

    python3 -m pip install --user huggingface_hub
    python3 src/stage15_download_pretrained.py

The models are public on Hugging Face, which Claude's sessions cannot reach. Files go to
models/pretrained/<name>/ (ignored by git: never committed or published). Files larger than 350 MB are
also split into parts of 350 MB so the session can copy them; the session joins them again.
TabPFN's weights may ask you to accept its licence on huggingface.co first; if that download fails, the
script says so and carries on with the others.

    chronos-bolt-small   amazon/chronos-bolt-small               (Chronos-Bolt, ~190 MB)
    timesfm-1.0-200m     google/timesfm-1.0-200m-pytorch         (TimesFM, ~800 MB)
    moirai-1.1-small     Salesforce/moirai-1.1-R-small           (Moirai, ~55 MB)
    lag-llama            time-series-foundation-models/Lag-Llama (Lag-Llama, ~30 MB)
    tabpfn-v2-reg        Prior-Labs/TabPFN-v2-reg                (TabPFN regressor, ~40 MB)
    finbert              ProsusAI/finbert                        (FinBERT, financial-news sentiment, ~440 MB; Stage 20)
"""
import os
import sys

MODELS = {
    'chronos-bolt-small': 'amazon/chronos-bolt-small',
    'timesfm-1.0-200m': 'google/timesfm-1.0-200m-pytorch',
    'moirai-1.1-small': 'Salesforce/moirai-1.1-R-small',
    'lag-llama': 'time-series-foundation-models/Lag-Llama',
    'tabpfn-v2-reg': 'Prior-Labs/TabPFN-v2-reg',
    'finbert': 'ProsusAI/finbert',
}
PART = 350 * 1024 * 1024


def split_big(folder):
    for root, _, files in os.walk(folder):
        for f in files:
            p = os.path.join(root, f)
            if '.part' in f or os.path.getsize(p) <= PART:
                continue
            with open(p, 'rb') as src:
                i = 0
                while True:
                    chunk = src.read(PART)
                    if not chunk:
                        break
                    with open(f'{p}.part{i:02d}', 'wb') as out:
                        out.write(chunk)
                    i += 1
            print(f'  split {f} into {i} parts')


def main():
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        sys.exit('Install the downloader first:  python3 -m pip install --user huggingface_hub')
    base = os.path.join('models', 'pretrained'); os.makedirs(base, exist_ok=True)
    ok = []
    for name, repo in MODELS.items():
        dest = os.path.join(base, name)
        print(f'downloading {name} from {repo} ...', flush=True)
        try:
            snapshot_download(repo_id=repo, local_dir=dest, allow_patterns=['*.json', '*.safetensors', '*.bin', '*.ckpt', '*.pt', '*.pth', '*.yaml', '*.txt', '*.md'])
            split_big(dest); ok.append(name)
        except Exception as e:
            print(f'  could not download {name}: {e}')
    print('\ndone:', ', '.join(ok) if ok else 'nothing')
    print('Tell Claude when this has finished.')


if __name__ == '__main__':
    main()
