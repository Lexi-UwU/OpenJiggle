import json
import math



class Mesh:
    def __init__(self):
        self.triangles = []
        self.path = ""
        self.points = []
        self.anchorPoints = []
        self.triIndexes = []
        self.origin = (0,0)
    def setOrigin(self,origin):
        self.origin = origin
    def load(self,path):
	    with open(path) as f:
	        self.data = json.load(f)
	    self.points = self.data["points"]
	    self.triangles = self.data["tris"]
	    self.anchorPoints = self.data["anchors"]
	    self.triIndexes = self.data["triIndexes"]
    def save(self,path):
	    save_data = {"tris":self.triangles,"points":self.points,"anchors":self.anchorPoints,"triIndexes":self.triIndexes}
	    self.data = save_data
	    print(save_data)
	    with open(path, "w") as f:
	        json.dump(save_data, f, ensure_ascii=False, indent=4)
    def addBindingPoint(self,point):
	    self.anchorPoints.append([x-y for x,y in zip(point,self.origin )])
	    for dist in range( 1,4):
	        for theta in range(0,360,int(360/10)):
	            self.anchorPoints.append([(x-y)+z for x,y,z in zip(point,self.origin ,(math.sin(math.radians(theta))*(dist/20),math.cos(math.radians(theta))*(dist/20)))])
    def setTriangles(self,triangles):
        self.triangles = triangles
        self.points = []
        for tri in self.triangles:
            #print(tri)
            for point in tri:
                point = [x-y for x,y in zip(point,self.origin )]
                if point not in self.points:
                    
                    self.points.append(point)
        #self.points = (dict(self.points))
        #print(self.points)
        
        for tri in self.triangles:
            indexTri = []
            for point in tri:
                point = [x-y for x,y in zip(point,self.origin )]
                indexTri.append(self.points.index(point))
        
