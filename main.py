import time
import JiggleMesh
from Core import *


if __name__ == "__main__":
    

    jiggle = JiggleManager()
    jiggle.AddCircle()
    

    
    mesh = JiggleMesh.Mesh()
    mesh.load("hair.jiggle")
    jiggle.AddObject(mesh.data, 30)


    startTime = time.time()
    
    simStartTime = time.time()
    
    LastRenderTime = 0
    
    while True:

        dt = time.time() - startTime
        startTime = time.time()
        
        jiggle.Render()
        
        
        jiggle.tick(dt,time.time()-simStartTime)
