"""Joins the pictures from make_tutorials.cjs into videos. Use: python join_tutorials.py <pictures> <static/video>"""
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import av

source, target = Path(sys.argv[1]), Path(sys.argv[2])


def join(name):
    pictures = sorted((source / name).glob("*.jpg"))
    with av.open(str(target / f"tutorial-{name}.mp4"), "w", options={"movflags": "faststart"}) as video:
        stream = video.add_stream("libx264", rate=30, options={"crf": "27", "preset": "medium"})
        size = stream.codec_context
        size.width, size.height, size.pix_fmt = 1280, 720, "yuv420p"
        for picture in pictures:
            with av.open(str(picture)) as image:
                frame = next(image.decode(video=0)).reformat(1280, 720, "yuv420p")
            frame.pts, frame.pict_type = None, 0       # 0: let the encoder choose, or every picture is stored whole
            video.mux(stream.encode(frame))
        video.mux(stream.encode())
    shutil.copy(pictures[72], target / f"tutorial-{name}.jpg")       # the finished title is the still picture
    return name


with ThreadPoolExecutor(4) as pool:
    print(list(pool.map(join, ["sources", "clock", "weak", "private"])))
