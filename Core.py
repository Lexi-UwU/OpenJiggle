import sys
import warnings
import math
import time




import turtle # TODO: Remove for release
# TODO: Documentation for this code is required

class Point:
	def __init__(self,x = 0, y = 0):
		self.x = x
		self.y = y

	def _getVal(self,val,name = "unnamed"):
		if (self.x != None):
			return val
		else:
			warnings.warn (f"Warning: Cannot get value of {name}, because {name} is null")
	def getX(self):
		return self._getVal(self.x,name = "x")
	def getY(self):
		return self._getVal(self.y,name = "y")
	def asTuple(self):
	    return (self.getX(),self.getY())

class PhysicsPoint:
    def __init__(self):
        self.boundPoint = None
        self.velX = 0
        self.velY = 0
        self.gravY = -1
        
        self.anchored = False
        self.anchor_point = None
        self.anchor_x = 0
        self.anchor_y = 0
        
    def bind(self,point):
        self.boundPoint = point
    def tick(self, dt = 0.1):
        self.velY += self.gravY*dt
        
        #self.collisions()
        
        self.boundPoint.x += self.velX*dt
        self.boundPoint.y += self.velY*dt
        
        #print(self.anchored)
        if self.anchored:
            print("BINDING")
            self.boundPoint.x = self.anchor_x + self.anchor_point.x
            self.boundPoint.y = self.anchor_y + self.anchor_point.y
            print(self.boundPoint.x,self.boundPoint.y)
    def setAnchorPoint(self,point):

        self.anchor_x = self.boundPoint.x - point.x
        self.anchor_y = self.boundPoint.y - point.y
        self.anchored = True
        self.anchor_point = point

    def collisions(self):
        #return
        if self.boundPoint.y < -20:
            self.boundPoint.y  = -20
            self.velY = abs(self.velY)*0.9
                #return
        if self.boundPoint.x < -20:
            self.boundPoint.x  = -20
            self.velX = abs(self.velX)*0.9
        if self.boundPoint.x > 20:
            self.boundPoint.x  = 20
            self.velX = abs(self.velX)*0.9
    
class Spring:
    def __init__(self,point1,point2): # These are physics points and not normal points
        self.p1 = point1
        self.p2 = point2
        self.rest_length = 10
        self.stiffness = 0.1
        self.dampening = 0.05
        self.mass = 1.0
    
    def tick(self,dt = 0.01):
        direction = [v1-v2 for v1,v2 in zip(self.p1.boundPoint.asTuple(),self.p2.boundPoint.asTuple())]
        current_distance = math.sqrt(sum([x**2 for x in direction]))
        
        
        if current_distance != 0:
            unit_direction = [v1/current_distance for v1 in direction]
        else:
            unit_direction = [0 for v1 in direction]
        springe_force_magnitude = self.stiffness * (current_distance - self.rest_length)
        
        relative_velocity = [v1-v2 for v1,v2 in zip((self.p1.velX,self.p1.velY),(self.p2.velX,self.p2.velY))]
        
        dampening_force_magnitude = sum([v1*v2 for v1,v2 in zip(relative_velocity,unit_direction)]) + self.dampening 
        
        total_force = (springe_force_magnitude + dampening_force_magnitude) * self.dampening
        
        self.p1.velX -= (unit_direction[0] * total_force / self.mass) * dt
        self.p1.velY -= (unit_direction[1] * total_force / self.mass) * dt
        
        self.p2.velX += (unit_direction[0] * total_force / self.mass) * dt
        self.p2.velY += (unit_direction[1] * total_force / self.mass) * dt
        


def GenerateCircle(bindingPointsPhys):
    points = []
    springs = []
    physPoints = []
    for theta in range(0,360,int(360/16)):
    
        for dis in range(8,12,4):
            point = Point()
            point.x = math.sin(math.radians(theta))*dis
            point.y = math.cos(math.radians(theta))*dis
            points.append(point)
            physPoint = PhysicsPoint()
            physPoint.bind(point)
            physPoints.append(physPoint)
            
            for bindingPointPhys in bindingPointsPhys:
            
                spring = Spring(physPoint,bindingPointPhys)
                spring.rest_length = math.sqrt(sum([x**2 for x in [v1-v2 for v1,v2 in zip(bindingPointPhys.boundPoint.asTuple(),physPoint.boundPoint.asTuple())]]))
                spring.stiffness = 6
                spring.dampening = 0.8
                spring.mass = 0.2
                springs.append(spring)
            
    for point1 in physPoints:
        for point2 in physPoints:
            if point1 != point2:
                exists = False
                for spring in springs:
                    if spring.p1 == point1 or spring.p1 == point2:
                        if spring.p2 == point1 or spring.p2 == point2:
                            exists = True
                            break
                if exists:
                    continue
                spring = Spring(point1,point2)
                spring.rest_length = math.sqrt(sum([x**2 for x in [v1-v2 for v1,v2 in zip(point1.boundPoint.asTuple(),point2.boundPoint.asTuple())]]))
                springs.append(spring)
    return points,physPoints,springs
    


class JiggleManager:
    def __init__(self):
        self.springs = []
        self.points = []
        self.physPoints = []
        self.bindingPoints = []
        self.boundOffsets = []
        self.bindingPointsPhys = []
        self.sub_steps = 8
        self.fixed_dt = 0.01
        self.accumulator = 0.0
        
        self.anchors = {}
        
    def AddObject(self,data,scale = 1, anchor_point = Point()):
        points = []
        springs = []
        physPoints = []
        
        
        bindingPointsPhys = []
        bindingPoints = []
    
        for bindX,bindY in data["anchors"]:
            bindingPoint = Point()
            
            bindingPoint.x = bindX * scale
            bindingPoint.y = bindY * scale
        
            bindingPointPhys = PhysicsPoint()
            bindingPointPhys.bind(bindingPoint)
            
            bindingPointPhys.setAnchorPoint(anchor_point)
            
            bindingPointsPhys.append(bindingPointPhys)
            bindingPoints.append(bindingPoint)
            
            
            
        self.bindingPoints.extend(bindingPoints)
        self.bindingPointsPhys.extend(bindingPointsPhys)
        
        for x,y in data["points"]:
            point = Point()
            point.x = x * scale
            point.y = y * scale
            points.append(point)
            physPoint = PhysicsPoint()
            physPoint.bind(point)
            physPoints.append(physPoint)
            
            
            for bindingPointPhys in bindingPointsPhys:
                #print(physPoint)
                
                distance = math.sqrt(sum([x**2 for x in [v1-v2 for v1,v2 in zip(bindingPointPhys.boundPoint.asTuple(),physPoint.boundPoint.asTuple())]]))
                
                if distance < 0.5*scale or True:
                    spring = Spring(physPoint,bindingPointPhys)
                    spring.rest_length = distance
                    spring.stiffness = 32
                    spring.dampening = 8
                    spring.mass = 0.2
                    springs.append(spring)
            
            
            
        for point1 in physPoints:
            for point2 in physPoints:
                if point1 != point2:
                    exists = False
                    
                    for spring in springs:
                        if spring.p1 == point1 or spring.p1 == point2:
                            if spring.p2 == point1 or spring.p2 == point2:
                                exists = True
                                break
                    if exists:
                        continue
                    distance = math.sqrt(sum([x**2 for x in [v1-v2 for v1,v2 in zip(point1.boundPoint.asTuple(),point2.boundPoint.asTuple())]]))
                    if distance < 0.1*scale or True:

                        spring = Spring(point1,point2)
                        spring.rest_length = distance
                        springs.append(spring)
                        spring.stiffness = 6
                        spring.dampening = 2
                        spring.mass = 0.2
        self.springs.extend(springs)
        self.points.extend(points)
        self.physPoints.extend(physPoints)
            
            
            
        
        
        
    def AddCircle(self):
        bindingPoints = []
        bindingPointsPhys = []
        
        boundOffsets = []

        for x in range(0,360,int(360/8)):
            print(x)
            
            bindingPoint = Point()
            bindingPoint.x += math.sin(math.radians(x))*2
            bindingPoint.y += math.cos(math.radians(x))*2
            bindingPointPhys = PhysicsPoint()
            bindingPointPhys.bind(bindingPoint)
            
            bindingPointsPhys.append(bindingPointPhys)
            bindingPoints.append(bindingPoint)
            
            boundOffsets.append((bindingPoint.x,bindingPoint.y))
        
        
        points,physPoints,springs = GenerateCircle(bindingPointsPhys)
        print("Generated Circle")
        self.boundOffsets.extend(boundOffsets)
        self.points.extend(points)
        self.physPoints.extend(physPoints)
        self.springs.extend(springs)
        self.bindingPoints.extend(bindingPoints)
        self.bindingPointsPhys.extend(bindingPointsPhys)
        
    def RenderPoints(self,points):
        turtle.penup()
        
        for point in points:
            #print(point.x,point.y)
            turtle.goto(point.x*10,point.y*10)
            turtle.dot()
    def RenderSprings(self,springs):
        for spring in springs:
            p1 = spring.p1.boundPoint
            p2 = spring.p2.boundPoint
            turtle.penup()
            turtle.goto(p1.getX()*10,p1.getY()*10)
            turtle.pendown()
            turtle.goto(p2.getX()*10,p2.getY()*10)
            turtle.penup()
    def Render(self,clear = True,update = True):
        turtle.tracer(0)
        if clear:
            turtle.clear()
        renderPoints = self.points.copy()
        renderPoints.extend(self.bindingPoints)
        turtle.color(0,1,0)
        print(len(self.springs))
        #self.RenderSprings(self.springs)
        turtle.color(1,0,0)
        self.RenderPoints(renderPoints)
        if update:
            turtle.update()
        
    def tick(self,dt,currentTime):
        self.accumulator += dt
        
        if self.accumulator > 0.2:
            self.accumulator = 0.2
        print(self.accumulator, self.fixed_dt, int(self.accumulator/self.fixed_dt))
        while self.accumulator >= self.fixed_dt:
            self.accumulator -= self.fixed_dt
        
            for spring in self.springs:
                spring.tick(self.fixed_dt)
            for point in self.physPoints:
                point.tick(self.fixed_dt)
            
            for bindingPointPhys in self.bindingPointsPhys:
                bindingPointPhys.tick()
            #for boundOffset, bindingPoint, bindingPointPhys in zip(self.boundOffsets,self.bindingPoints,self.bindingPointsPhys):
                
                #bindingPoint.x = boundOffset[0]+math.sin(math.radians(currentTime*40))*5
                #bindingPoint.y = boundOffset[1]+math.sin(math.radians(currentTime*80))*10
                #bindingPointPhys.velX = 0
                #bindingPointPhys.velY = 0
                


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
