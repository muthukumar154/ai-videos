# The Last Head Count in DaVinci Resolve

## 1. Open the film
1. Open DaVinci Resolve and make a **New Project**. Name it `The Last Head Count`.
2. Click the gear at the bottom right. Set **Timeline resolution** to 1920 x 1080 HD and **Timeline frame rate** to 24. Click **Save**.
3. Open the **Edit** page. Drag the `media` folder from Finder into the **Media Pool** (top left). If Resolve asks to change the frame rate, click **Don't Change**.
4. Choose **File > Import > Timeline** and pick `TIMELINE.fcpxml`. Click **OK**.
5. If that fails, do step 4 again with `TIMELINE-backup.xml`.

You should see 13 scenes, a black gap, the title and the credits, 1 minute 43 seconds in all. The black bars are on the track above. Three sound tracks are below: voices, effects, atmosphere.

## 2. Add the subtitles
Choose **File > Import > Subtitle** and pick `subtitles-english.srt`. Drag it from the Media Pool to the very start of the timeline.

## 3. Colour
The scenes have no colour look yet, so they look plain. That is correct.
1. Open the **Color** page and click a scene.
2. Start with **Lift** (dark parts), **Gamma** (middle) and **Gain** (bright parts). Keep the night cold and blue, and the torch warm.
3. Do not colour the black bars, the title or the credits.

Want the colours from version 3 as a start? In **Project Settings > Color Management**, click **Open LUT Folder**, copy the `looks` folder into it, and click **Update Lists**. On the Color page, right-click the scene's node, choose **LUT > looks**, and pick the look with the same name as the scene. The glow, film grain and dark corners of version 3 are not in the looks.

## 4. Sound
Open the **Fairlight** page. Each track has its own volume. Keep the voices clearly on top. The loudest point should stay below -1 dB.

## 5. Export
Open the **Deliver** page. Choose **H.264 Master**, 1920 x 1080, 24 frames a second. To show subtitles in the picture, open **Subtitle Settings**, tick **Export Subtitle** and choose **Burn into video**. Click **Add to Render Queue**, then **Render All**.

Keep the `media` folder in this place. If you move it, Resolve will show the clips as offline.
