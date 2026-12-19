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
