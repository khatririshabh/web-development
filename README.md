# ExtraaLearn lead review

The fitted random forest scores one course enquiry at a time. The output is a ranking score for follow-up. It does not measure the effect of a call. Use fictional inputs for the demonstration.

[Open the live lead review form](https://extraalearn-lead-review.adeptcurio64.chatgpt.site/) · [Check the service](https://extraalearn-lead-review.adeptcurio64.chatgpt.site/health)

The website sample loads automatically. Select **Mobile app enquiry** to compare it or edit the fields and select **Score lead**.

## Flask and Streamlit

[Backend](python/backend) · [Frontend](python/frontend) · [Docker Compose](python/compose.yaml)

To get this branch, run the following command.

```sh
git clone --single-branch --branch extraalearn https://github.com/khatririshabh/web-development.git ExtraaLearn
cd ExtraaLearn/python
```


In the python directory run `docker compose up --build -d`. Visit http://127.0.0.1:8501 for the Streamlit form. Flask serves GET /health and POST /predict on http://127.0.0.1:5055. Run `docker compose down` in the same folder to stop the two containers.

## Web deployment

The server-side JavaScript version implements the fitted column transformation and all 120 trees. It accepts the same 13 inputs and produces the same two classes as Flask. The page posts to /predict and shows the returned score and follow-up recommendation. No contact details are required. The application does not save enquiries.

Run `node scripts/test.mjs` with Node 22 or newer to check both examples and validation. To run locally use `node scripts/dev.mjs --port 3000`, then visit http://127.0.0.1:3000. There are no npm dependencies.

To rebuild the JavaScript model after modifying the page or the service, use Python 3.12 with the package versions in python/backend/requirements.txt. From the repository root run `python scripts/export_model.py`. Only load the trusted fitted model included with this project. The export embeds the prepared page and model in worker/index.js. The hosting build uses the generated file.

To send a single example to the public service from the repository root, run the following code with Python and requests.

```python
from pathlib import Path
import json
import requests

example = json.loads(Path("python/backend/schema.json").read_text())["example"]
endpoint = "https://extraalearn-lead-review.adeptcurio64.chatgpt.site/predict"
response = requests.post(endpoint, json=example, timeout=20)
response.raise_for_status()
print(response.json())
```

## Checks

The website sample returns class 1 with score 0.978163. The mobile app sample returns class 0 with score 0.005732. The two implementations matched on all 4,612 records to six decimal places in local checks, including the 925 held-out leads. The dataset is excluded from this repository.
