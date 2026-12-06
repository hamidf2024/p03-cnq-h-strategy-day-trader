import time, torch
print('torch', torch.__version__, '| mps available:', torch.backends.mps.is_available())
for dev in (['mps'] if torch.backends.mps.is_available() else []) + ['cpu']:
    x = torch.randn(2048, 2048, device=dev); torch.matmul(x, x)
    if dev == 'mps': torch.mps.synchronize()
    t = time.time()
    for _ in range(20): y = torch.matmul(x, x)
    if dev == 'mps': torch.mps.synchronize()
    print(dev, 'seconds for 20 matrix products (2048x2048):', round(time.time() - t, 3))
