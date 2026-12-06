# Stabilise an ISNet mask video: temporal median (7 frames) -> threshold -> fill/close -> slight dilate -> soft edge
# -> short temporal average. Removes per-frame hair-strand flicker by making a solid, steady silhouette.
import sys, subprocess, numpy as np, cv2
src, dst = sys.argv[1], sys.argv[2]
W, H = 1920, 874
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
M = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
n = len(M); out = []
k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
k_dil = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
solid = []
for i in range(n):
    win = M[max(0, i-3):i+4]
    med = np.median(win, axis=0).astype(np.uint8)
    b = (med > 110).astype(np.uint8) * 255
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, k_close)
    cnts, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)   # fill holes, keep big shapes only
    f = np.zeros_like(b)
    for c in cnts:
        if cv2.contourArea(c) > 4000: cv2.drawContours(f, [c], -1, 255, -1)
    f = cv2.dilate(f, k_dil)
    solid.append(cv2.GaussianBlur(f, (0, 0), 3).astype(np.float32))
for i in range(n):   # 3-frame average of the solid shapes
    out.append(np.mean(solid[max(0, i-1):i+2], axis=0).astype(np.uint8))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'ffv1', dst], stdin=subprocess.PIPE)
for o in out: p.stdin.write(o.tobytes())
p.stdin.close(); p.wait()
# flicker metric inside the lyric band of the P7 window (frames for out 27.66..30.57)
a, b = int((27.66-18.70)*24), int((30.57-18.70)*24)
band = slice(400, 620)
def flick(X): X = np.asarray(X, np.float32)[a:b, band]; return np.abs(np.diff(X, axis=0)).mean()
print(f'flicker before {flick(M):.2f}  after {flick(out):.2f}')
