import time
from Core import *


if __name__ == "__main__":
    

    jiggle = JiggleManager()
    jiggle.AddCircle()
    
    jiggleLowFps = JiggleManager()
    jiggleLowFps.AddCircle()


    startTime = time.time()
    
    simStartTime = time.time()
    
    LastRenderTime = 0
    
    while True:

        dt = time.time() - startTime
        startTime = time.time()
        
        jiggle.Render()
        
        
        jiggle.tick(dt,time.time()-simStartTime)
