

#Just a general purpose image proscessor
#It just redirects calls
#This is to make it easy for it to use different engines




_OPENJIGGLE_IMG_CORE = "PIL" #Defaults to the pillow core

if _OPENJIGGLE_IMG_CORE == "PIL":
    import PIL
    from PIL import Image
    

class _pixel:
    def __init__(self,data,mode):
        self.data = data
        self.mode = mode
        self.x = 0
        self.y = 0
    def getRGB(self):
        if self.mode == "RGB":
            return self.data
        if self.mode == "RGBA":
            return self.data[:3] # :o >:3c
    def getRGBA(self):
        if self.mode == "RGB":
            return self.data + [255]
        if self.mode == "RGBA":
            return self.data
    def getA(self):
        if self.mode == "RGB":
            return self.data[0]
        if self.mode == "RGBA":
            return self.data[3]
    def getMODE(self,mode):
        if mode == "RGB":
            return self.getRGB()
        if mode == "RGBA":
            return self.getRGBA()
        if mode == "A":
            return self.getA()
            

class image:
	def __init__(self):
		self.data = []
		self.height = 0
		self.width = 0
	def load(self, filename):
	    self.height,self.width, self.data = _openImage(filename)
	def _getIndex(self,x,y):
	    return (self.width*x)+y
	def getPixel(self,x,y,mode):
	    return self.data[self._getIndex(x,y)].getMODE(mode)
	
#OMG this function is going to get so large when more cores are added *sobs*
def _openImage(filename):
    if _OPENJIGGLE_IMG_CORE == "PIL":
        im = Image.open(filename)
        height,width = im.size
        data = []
        print(im.mode)
        if im.mode in ["RGB","RGBA"]:
            for x in range(im.width):
                for y in range(im.height):
                    pixel = _pixel(im.getpixel((x,y)),im.mode)
                    data.append(pixel)
        return height,width,data
        
if __name__ == "__main__": 
    im = image()
    im.load("hair-rgba.png")
    
    import turtle
    
    print(im.getPixel(0,0,"RGB"))
    turtle.colormode(255)
    turtle.tracer(im.width)
    turtle.penup()
    for x in range(im.width):
        for y in range(im.height):
            turtle.goto(x,y)
            r,g,b,a = im.getPixel(x,y,"RGBA")
            if a > 0:
                turtle.color(a,a,a)
                turtle.dot()
            
    


