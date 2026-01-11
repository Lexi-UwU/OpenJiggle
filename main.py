import sys
import warnings
import math

# TODO: seperate into multible files and orginise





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
        self.gravY = 0.0
        
    def bind(self,point):
        self.boundPoint = point
    def tick(self, dt = 0.1):
        self.velY -= self.gravY*dt
        self.collisions()
        self.boundPoint.x += self.velX*dt
        self.boundPoint.y += self.velY*dt
        
    def collisions(self):
        return
        if self.boundPoint.y < -10:
            self.boundPoint.y  = -10
            self.velY = abs(self.velY)*0.5
    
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
        
        print(current_distance)
        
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
        






if __name__ == "__main__":
    import turtle
    def RenderPoints(points):
        turtle.penup()
        
        for point in points:
            #print(point.x,point.y)
            turtle.goto(point.x*10,point.y*10)
            turtle.dot()
    def RenderSprings(springs):
        for spring in springs:
            p1 = spring.p1.boundPoint
            p2 = spring.p2.boundPoint
            turtle.penup()
            turtle.goto(p1.getX()*10,p1.getY()*10)
            turtle.pendown()
            turtle.goto(p2.getX()*10,p2.getY()*10)
            turtle.penup()
    def Render(points,springs):
        turtle.tracer(0)
        turtle.clear()
        RenderPoints(points)
        RenderSprings(springs)
        turtle.update()
        

    point1 = Point()
    point1Phys = PhysicsPoint()
    point1Phys.velX = -1
    
    point2 = Point()
    point2Phys = PhysicsPoint()
    point2Phys.velX = -1
    
    

    point1Phys.bind(point1)
    point2Phys.bind(point2)
    
    spring1 = Spring(point1Phys,point2Phys)
    
    while True:
    
        Render([point1, point2],[spring1])
        
        point1Phys.tick(0.01)
        point2Phys.tick(0.01)
        
        spring1.tick(0.01)
        
        point2.x = 0
        point2.y = 0
        point2Phys.velX = 0
        point2Phys.velY = 0
        
