# Diffusion Image Generator App Sample

A simple Flask web app for real-time AI image generation using a diffusion model API.  
Users can enter prompts to generate images and instantly preview results in the browser.  
Includes a per-session 2-minute cooldown for image generation.

---

## Features

- Enter a text prompt and generate AI-created images
- Images are displayed instantly in the web browser
- 2-minute cooldown enforced per user session
- Easy deployment to Heroku

## Preparation
- Install the CLI Plugin
```
heroku plugins:install @heroku/plugin-ai
```

## Deploying to Heroku
```
$ git clone https://github.com/BoomLEE/text-to-image-heroku-ai-app-sample.git
$ cd text-to-image-heroku-ai-app-sample
$ heroku create
$ heroku addons:create heroku-inference:stable-image-ultra -- --region=us
$ git push heroku main
$ heroku open
```
