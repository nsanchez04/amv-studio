# anime character masks (skytnt anime-seg ISNet) for the picture area of base_video, between t0 and t1 (output time)
import sys, subprocess, numpy as np, onnxruntime as ort, cv2, time
video, t0, t1, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
W, H = 1920, 874
sess = ort.InferenceSession('/home/user/amv/models/isnetis.onnx', providers=['CPUExecutionProvider'])
cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0}', '-i', video, '-t', f'{t1-t0}', '-vf', 'crop=1920:874:0:103', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                        '-c:v', 'ffv1', out], stdin=subprocess.PIPE)
s = 1024 / W; nh = int(H * s); pad = (1024 - nh) // 2
n = 0; st = time.time()
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    x = cv2.resize(img, (1024, nh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    canvas = np.zeros((1024, 1024, 3), np.float32); canvas[pad:pad+nh] = x
    m = sess.run(None, {'img': canvas.transpose(2, 0, 1)[None]})[0][0, 0][pad:pad+nh]
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    enc.stdin.write((np.clip(m, 0, 1) * 255).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait()
print(f'{n} frames, {(time.time()-st)/max(n,1):.2f}s/frame', file=sys.stderr)
