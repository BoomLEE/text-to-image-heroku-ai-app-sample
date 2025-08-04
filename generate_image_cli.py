import requests
import json
import os
import base64
import subprocess
import sys

# Global variables for API endpoint, authorization key, and model ID from Heroku config variables
ENV_VARS = {
    "DIFFUSION_URL": os.environ.get("INFERENCE_URL"),
    "DIFFUSION_KEY": os.environ.get("INFERENCE_KEY"),
    "DIFFUSION_MODEL_ID": os.environ.get("INFERENCE_MODEL_ID")
}

# Assert the existence of required environment variables, with helpful messages if they're missing.
for k, v in ENV_VARS.items():
    if v is None:
        raise Exception(f"Environment variable {k} is not set.")

def open_image_file(filename):
    """
    Opens an image file using the default image viewer based on the operating system.
    """
    try:
        if sys.platform == "darwin":  # macOS
            subprocess.run(["open", filename], check=True)
        elif sys.platform == "win32":  # Windows
            subprocess.run(["start", filename], shell=True, check=True)
        elif sys.platform == "linux":  # Linux
            subprocess.run(["xdg-open", filename], check=True)
        else:
            print("Automatic image opening is not supported on this platform.")
    except Exception as e:
        print(f"Failed to open image: {e}")


def parse_image_output(response, payload, open_image=False, filename=None):
    if response.status_code == 200:
        result = response.json()
        if(result["data"][0]["b64_json"]):
            # Generate a default filename if none provided, based on the prompt
            if not filename:
                filename = payload["prompt"][:20].replace(" ", "_").lower() + ".png"
            with open(filename, "wb") as f:
                f.write(base64.b64decode(result["data"][0]["b64_json"]))
            print(f"Image saved as {filename}")

            # Open the image if flag is set
            if open_image:
                open_image_file(filename)
        else:
            #for debug
            filename = f"last_response.json"
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print("An error has occurred. The result has been saved to last_response.json and can be used for debugging.")
    else:
        print(f"Request failed: {response.status_code}, {response.text}")


def generate_image(payload, open_image=False, filename=None):
    """
    Generates an image using the Stability AI Stable Image Ultra model and saves it to a file.

    Parameters:
        - payload (dict): dictionary containing parameters for the image generation
        - open_image (bool): flag to open the image automatically after generation
        - filename (str): name of the saved file (defaults to a truncated version of the prompt)

    Returns:
        - saves the generated image to a file and optionally opens it
    """
    # Set headers using the global API key
    HEADERS = {
        "Authorization": f"Bearer {ENV_VARS['DIFFUSION_KEY']}",
        "Content-Type": "application/json"
    }
    endpoint_url =  ENV_VARS['DIFFUSION_URL'] + "/v1/images/generations"
    print("endpoint URL: "+ endpoint_url)
    print("payload"+ payload)
    response = requests.post(endpoint_url, headers=HEADERS, data=json.dumps(payload))

    parse_image_output(response=response, payload=payload, open_image=open_image, filename=filename)


if __name__ == "__main__":
    # Get user prompt from CLI
    prompt = input("Enter your prompt: ")

    # Example payload
    payload = {
        "model": ENV_VARS["DIFFUSION_MODEL_ID"],
        "prompt": prompt,
        "aspect_ratio": "16:9",
        "output_format": "png",
        "seed": 123,
        #"negative_prompt": "crowded, noisy, chaotic"
    }

    # Generate the image with the given payload
    generate_image(payload, open_image=True)
