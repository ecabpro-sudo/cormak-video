# Cormak AI Video Generator for Python

Test a product pitch with a four-second clip before producing a full campaign. This official AI Video Generation SDK turns a prompt or a starting image into an MP4 through Cormak's Python AI Video API.

Cormak is a multifunctional AI platform for entrepreneurs testing a business idea on a small budget. Build a site, create product visuals and prepare marketing content in one workspace.

[Homepage](https://cormak.app/) · [Studio](https://app.cormak.app/video) · [Registration](https://app.cormak.app/?lang=en) · [Documentation](https://cormak.app/api/docs) · [API keys](https://app.cormak.app/api) · [Source](https://github.com/ecabpro-sudo/cormak-video)

[Quote a four-second product shot before enabling paid submission](https://cormak-group.gitlab.io/video/) in the Cormak API field guide.

## How do I get an API key?

1. [Register with Cormak](https://app.cormak.app/?lang=en) using Sign up and verify your email. Developer API access requires Pro, Business or Elite.
2. Open the [API dashboard](https://app.cormak.app/api), create a key and copy it once. Set CORMAK_API_KEY in your server's secret manager. Keep it out of notebooks, browser code and Git.
3. Call `client.account()` to check `ai_credits`, key limits and `ai_consent_required`. If needed, accept AI processing in [Settings](https://app.cormak.app/settings).

## Text to Video quickstart

Requires Python 3.10+ with no runtime dependencies. Run `python -m pip install cormak-video` and set the environment variable before running this example.

```python
from uuid import uuid4
from cormak_video import Client

client = Client()
options = {
    "prompt": "A paper boat glides across a still pond, slow tracking shot",
    "model": "veo-3.1-lite",
    "duration_seconds": 4,
    "resolution": "720p",
    "audio": False,
}
price = client.quote(**options)
print(price["credits"], price["currency"])
if input("Spend credits? Type yes to continue: ") == "yes":
    request_id = str(uuid4())
    print("Request", request_id, flush=True)
    job = client.submit(request_id=request_id, max_credits=price["credits"], **options)
    print("Job", job["id"], flush=True)
    output = client.wait(job["id"])
    # Keep this temporary signed link private.
    result_url = output["url"]
    print("Ready", output.get("mime_type"))
```

## How does Image to Video work?

Replace the options above before quoting. Use PNG, JPEG or WebP up to 2,250,000 bytes per file. Only submit material you have permission to process.

```python
from cormak_video import image

options = {
    "image": image("product.jpg"),
    "prompt": "Slow camera push toward the bottle, soft window light",
    "duration_seconds": 8,
    "aspect_ratio": "9:16",
}
```

Use a portrait frame for a social teaser or a landscape frame for a landing page. For a catalog batch, test one SKU first and review the label and motion before submitting the rest.

## Is Cormak a Higgsfield Alternative for a small team?

If you already use Cormak for your website, you can spend the same AI credits on video and compare model quotes in Python before committing to a batch. On December 19, 2026, the quickstart returned **7 AI credits** for four seconds of Veo 3.1 Lite at 720p without audio. Ten drafts at that rate cost 70 credits. Check [billing](https://app.cormak.app/billing) for your plan.

[Higgsfield's US pricing](https://higgsfield.ai/pricing.md) lists Starter at $19 per month for 270 credits on that date. Credits have different values across platforms. Compare the same model, duration, audio, resolution and API access before estimating dollar savings. We could not verify an equivalent per-clip API rate.

The SDK checks the live quote against max_credits immediately before submission. This is a client-side check. The video endpoint does not lock the price between requests.

## How do I recover a job or handle errors?

- `client.models()` lists current options. `client.status(job_id)` returns the job including status and credits. Use the job ID to resume polling after a restart.
- `client.wait(job_id, timeout=900, interval=10)` returns output metadata. Fetch the temporary URL privately without an Authorization header. Request status again for a fresh URL while the asset is retained.
- Catch `cormak_video.CormakError` and inspect `.code` and `.status`. Check the key on 401, review billing on insufficient_credits and back off on 429. Invalid local input can raise ValueError.
- TimeoutError stops polling only. If submission lost its response, repeat the same payload with the original request UUID to avoid duplicate charges. Never automatically resubmit an unknown result under a fresh ID.

Run tests with `python -m pip install pytest` followed by `python -m pytest`. Tests simulate the API and consume no credits.

## Official Cormak SDKs

Use a server-side SDK to track generation jobs from your application. Choose the client for your runtime and keep the request ID with your queue record.

| Task | PHP | Python |
| --- | --- | --- |
| Video | [PHP guide](https://cormak.app/developers/php-ai-video-generator) · [Source](https://github.com/ecabpro-sudo/cormak-video-php) · [Composer](https://packagist.org/packages/cormak/video) | [Python SDK](https://github.com/ecabpro-sudo/cormak-video) |
| 3D | [PHP guide](https://cormak.app/developers/php-ai-3d-generator) · [Source](https://github.com/ecabpro-sudo/cormak-3d-php) · [Composer](https://packagist.org/packages/cormak/3d) | [Python SDK](https://github.com/ecabpro-sudo/cormak-3d) |
