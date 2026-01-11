import time
import JiggleMesh
from Core import *


if __name__ == "__main__":
    

    jiggle = JiggleManager()
    #jiggle.AddCircle()
    

    
    mesh = JiggleMesh.Mesh()
    mesh.load("hair.jiggle")
    
    anchor = Point()
    
    jiggle.AddObject(mesh.data, 30, anchor)


    startTime = time.time()
    
    simStartTime = time.time()
    
    LastRenderTime = 0
    
    while True:

        dt = time.time() - startTime
        startTime = time.time()
        
        jiggle.Render()
        
        
        jiggle.tick(dt,time.time()-simStartTime)
        anchor.x = math.sin(math.radians((time.time()-simStartTime)*40))*5
        anchor.y = math.sin(math.radians((time.time()-simStartTime)*80))*10
