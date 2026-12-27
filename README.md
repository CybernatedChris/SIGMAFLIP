<h1 align="center">
  <img src="https://github.com/CybernatedChris/SIGMAFLIP/blob/main/sf/assets/img/sigmoid.png">
  SIGMAFLIP
  <img src="https://github.com/CybernatedChris/SIGMAFLIP/blob/main/sf/assets/img/sigmoid.png">
</h1>

The ultimate tool for shitposting on Flipnote Studio. Or in other words, a FOSS Python alternative to the traditional SignaPic DSi, with video frame splitting and other rich features.

> [!WARNING]
> While this tool only signs pictures/split video frames into readable JPEGs, I am NOT liable on what you use this tool for or what content you convert. Please proceed at your own risk!

## What it is and what it's not
✔ Another JPEG signer for the DSi, focused primarily for Flipnote Studio. <br>
✔ An open source SignaPic DSi alternative <br>
❌ A PPM encoder <br>
❌ Compatible with Flipnote Studio 3D <br>

## Where did the name originated?
The name "SIGMAFLIP" is a cheesy pun named after SignaPic DSi. SIGMAFLIP is preferred to be in all caps like with MF DOOM. We all know SignaPic DSi is mainly used for Flipnote Studio, hence where FLIP came from, and the tool has more flexible features than SignaPic already has, so it's the ultimate sigma JPEG signer out there 💪🗿🔥 

## Why did you make SIGMAFLIP?
By pure accident. The story is, I thought that I can use this tool to only split the frames of a video with FFmpeg and math, then port all of them into SignaPic until I remembered seeing the dsi_jpeg_signer_tool I found earlier. Yes SignaPic does work, but I feel like there should be some newer features that would make flipnoting better. SignaPic is already getting dated, I want something cross-platform and up to date.

## What's the purpose of this tool? Can I get banned from unofficial Hatena servers, such as Sudomemo, by using this?
The purpose is to obviously convert frames or pictures into a readable DSi format... To give some idea, perhaps record something on your phone and convert it with SIGMAFLIP, or make a stop motion animation with your camera and take all the frames then convert them back into Flipnote Studio (you have the DSi/3DS that does this), make pixel art on your PC, or convert a funny meme and port the frames into SIGMAFLIP, then port every frame back to Flipnote Studio. That's all I can suggest! For the bans, no. The only ban you could get is ***flipnote signing***. Both SIGMAFLIP and SignaPic are DSi JPEG signers, not flipnote encoders.

## How to use this?
Choose the dropdown mode between Video Frames or Still Images, then click the <img width=30 src=https://github.com/CybernatedChris/SIGMAFLIP/blob/main/sf/assets/img/upload.png> button, or drag and drop your media into SIGMAFLIP, or copy one or multiple images and click "Paste" in Still Image mode. For Video Frames, choose any video supported by SIGMAFLIP, GIFS are considered a video format. For Still Images, uploading one single image can only output HNI_0001.JPG, not the entire folder structure. Otherwise you can upload multiple images and convert and sort them all from there.

### Importing images onto a 3DS 
The DCIM structure for the 3DS is very much the same as the DSi, just different naming. Unlike the DSi, **you don't need to delete a pit.bin file. Use the 3DS Camera instead.**

## SignaPic DSi and SIGMAFLIP Differences:
|       | SignaPic DSi | SIGMAFLIP |
|-------|--------|---------|
| Platform | Windows Only* | Cross Platform** |
| Video support? | ❌ | ✔ |
| File Format | JPEG only | PNG, JPEG/JPG, WEBP, BMP (Still Images) MP4 AVI MOV MKV GIF (Video Frames)|
| Last Activity | around 2019 to 2022 | 2026 and beyond (until I say so) |
| Other known features | Resizing, widecut, and proportionate images, DPI optimization | More resizing options such as title layout, additional filters, black/white/custom backgrounds, display inversion, DCIM tree or SFPart_X tree exporting layouts, 3DS support, auto pit.bin deletion, separate highlight layers, video export watermark, continuous frame/image exporting|

*Works natively under Wine <br />
**Desktop only

## What you need (for manually executing):
- Latest Python recommended, at least Python 3.10 for it's minimum
- FFmpeg

### Manual execution
#### By manually running, be sure to keep the assets folder in the same directory as the main.py script, or else you will encounter errors. <br>

Clone the repo or download the source code from the [releases](https://github.com/CybernatedChris/SIGMAFLIP/releases): <br>
```git clone https://github.com/CybernatedChris/SIGMAFLIP.git```

Windows steps: <br>
cd into the SIGMAFLIP's folder, then run: <br>
```pip install -r requirements.txt``` <br>
and then <br>
```py main.py```


Mac/Linux steps (or Windows optionally): <br>
It's best to make a virtual environment, Linux refuses to run pip on the main system.
```
python -m venv sfvenv

source sfvenv/bin/activate

cd SIGMAFLIP # or wherever SIGMAFLIP's path is located

pip install -r requirements.txt

python main.py
```

## Screenshots
<img width="252" height="327" alt="videopreview" src="https://github.com/user-attachments/assets/57f49ad2-1951-4510-8977-d35832545b5d" />
<img width="252" height="327" alt="videopreviewtiles" src="https://github.com/user-attachments/assets/c141ec6b-4c8c-4405-97dc-e47665e3016f" />
<img width="252" height="327" alt="imagepreview" src="https://github.com/user-attachments/assets/63d77290-d581-4ba2-ba34-576c2b979a3c" />
<img width="282" height="417" alt="newgridviewimageselector" src="https://github.com/user-attachments/assets/1b16fac0-e960-44e6-8f28-a8fb1f1cef7a" />


###### Screenshots as of v1.4

## Video Demos
### Running on Windows 10 22H2


https://github.com/user-attachments/assets/9e2297c7-49e7-442e-bb67-1baf85f2d0d5
##### Usage with the exe version and on melonDS

https://github.com/user-attachments/assets/207b9a6a-fb30-494b-ace5-4c700dc1d8e0
##### Usage with the exe version and on a 3DS

### Running on Hannah Montana Linux 26

https://github.com/user-attachments/assets/0ee907e4-f77b-4ac9-8c5d-e226bc104fe9
##### Usage with the AppImage and on melonDS

###### Demo videos as of v1.4

## Limitations

### Video/GIF Frame Exporting
In some cases, videos/GIFs can have a low frame count. When you increase your speed, your videos/GIFs may produce fewer frames, resulting your flipnote to be faster than what you see

Video frames can produce duplicates depending if frames and the frame speed have a mismatch

## Special Thanks
- cimo95: inspiration of the SIGMAFLIP [(see SignaPic DSi here)](https://gbatemp.net/threads/signapic-dsi-simple-step-to-import-any-jpg-images-into-nintendo-dsi.552288/)
- MrNbaYoh: the source of how to sign pictures into the DSi https://github.com/MrNbaYoh/dsi_jpeg_signature_tool

####

## License
Due to the nature of this code being slopped together (except for the art) and some sprinkled in shitpost humor, this project is licensed under the WTFPL license, thus the reason why I closed this project from future issues or pull requests. I have no interest of working on this tool full time unless if I hit into a bug or have a cool feature in mind, considering it to be a hobby project. Here's what you can do: fork the project, code (or vibe on it) even more, or just do whatever the fuck you want!

<a href="http://www.wtfpl.net/"><img
       src="http://www.wtfpl.net/wp-content/uploads/2012/12/wtfpl-badge-4.png"
       width="80" height="15" alt="WTFPL" /></a>

       
**(SIGMAFLIP is not in relation with cimo95, MrNbaYoh, Nintendo, and Flipnote Studio. All sounds and Flipnote Studio belong to Nintendo.)**
