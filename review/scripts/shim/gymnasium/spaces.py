import numpy as np
class Box:
    def __init__(self, low, high, shape=None, dtype=np.float32):
        self.low=np.asarray(low,dtype=dtype); self.high=np.asarray(high,dtype=dtype)
        if shape is not None and self.low.shape!=tuple(shape): self.low=np.full(shape,self.low,dtype=dtype); self.high=np.full(shape,self.high,dtype=dtype)
        self.shape=self.low.shape; self.dtype=dtype
    def contains(self,x):
        x=np.asarray(x); return x.shape==self.shape and bool(np.all(x>=self.low-1e-9) and np.all(x<=self.high+1e-9))
    def sample(self): return np.random.uniform(self.low,self.high).astype(self.dtype)
