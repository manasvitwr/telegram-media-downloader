# Telegram Media Downloader

A Python tool for downloading all media files from a public or private Telegram channel to a specified directory on your system. The tool saves every detected media file as you scroll through the channel’s complete message history.

## Prerequisites

* Python 3.8 or newer
* An active Telegram account (with access to the target channel)

## Features

* Downloads all images, videos, and media from any Telegram channel (public or private)
* Allows you to specify the output directory for downloaded files
* Authenticates securely via Telegram QR code login
* Automatically scrolls through the entire channel to gather all media
* Simple, user-friendly terminal interface

## Usage

1. Install dependencies  
```bash
pip install playwright
playwright install chromium
```
2. Run the script, paste the Telegram channel link and add directory path where the media should be saved.

```bash
python main.py "channel_link" -d "downloaded_media_directory"
```
4. Scan the Telegram QR code with your device to authenticate.
5. Go to the target channel.
6. The tool will then automatically scroll to the top of the channel and download all available media files to your chosen directory (scroll manually for channels with long history).
7. Check the output folder for all the downloaded media after completion.

## Disclaimer

- Only use this tool for personal backup of channels you have permission to access and download content from.
- Do not use on channels without the administrator’s or owner’s consent.
- Downloaded media is for personal use only—redistribution may violate Telegram or copyright rules.
- Manually direct to target channel and scroll to the top if auto-scroll is inefficient.


