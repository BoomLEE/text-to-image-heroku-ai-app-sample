import os
import json
import base64
import requests
from flask import Flask, render_template, request, flash
from datetime import datetime, timedelta

app = Flask(__name__)

# 環境変数の取得（HerokuのAPI情報）
ENV_VARS = {
    "DIFFUSION_URL": os.environ.get("DIFFUSION_URL"),
    "DIFFUSION_KEY": os.environ.get("DIFFUSION_KEY"),
    "DIFFUSION_MODEL_ID": os.environ.get("DIFFUSION_MODEL_ID")
}
for k, v in ENV_VARS.items():
    if v is None:
        raise Exception(f"環境変数 {k} が設定されていません。")

def generate_image_base64(prompt, aspect_ratio="16:9", negative_prompt=None, seed=None):
    payload = {
        "model": ENV_VARS["DIFFUSION_MODEL_ID"],
        "prompt": prompt,
        "aspect_ratio": aspect_ratio,
        "output_format": "png",
        "response_format": "base64"
    }
    if negative_prompt:
        payload["negative_prompt"] = negative_prompt
    if seed:
        payload["seed"] = seed

    headers = {
        "Authorization": f"Bearer {ENV_VARS['DIFFUSION_KEY']}",
        "Content-Type": "application/json"
    }
    url = ENV_VARS["DIFFUSION_URL"] + "/v1/images/generations"
    response = requests.post(url, headers=headers, data=json.dumps(payload))

    if response.status_code == 200:
        result = response.json()
        b64_data = result["data"][0]["b64_json"]
        return b64_data
    else:
        print(f"Error: {response.status_code}, {response.text}")
        return None

@app.route("/", methods=["GET", "POST"])
def index():
    image_b64 = None
    user_prompt = ""
    now = datetime.utcnow()
    cooldown_seconds = 120  # 2分

    # セッションから最後の実行時刻を取得
    last_run = session.get("last_run")
    if last_run:
        last_run = datetime.fromisoformat(last_run)

    if request.method == "POST":
        user_prompt = request.form.get("prompt", "")
        negative_prompt = request.form.get("negative_prompt", "")

        # 前回実行から2分未満ならブロック
        if last_run and (now - last_run).total_seconds() < cooldown_seconds:
            wait_sec = int(cooldown_seconds - (now - last_run).total_seconds())
            flash(f"次の生成は {wait_sec} 秒後に実行できます。お待ちください。")
        elif user_prompt.strip():
            image_b64 = generate_image_base64(
                user_prompt,
                negative_prompt=negative_prompt or None
            )
            if not image_b64:
                flash("画像生成に失敗しました。APIや環境変数の設定をご確認ください。")
            else:
                # 生成成功時のみ、タイムスタンプ更新
                session["last_run"] = now.isoformat()
        else:
            flash("プロンプトを入力してください。")

    return render_template("index.html", image_b64=image_b64, user_prompt=user_prompt)

if __name__ == "__main__":
    app.run(debug=True)

