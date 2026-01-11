
import img


def getByUV(im,uv):
    return im.getPixel(int(uv[0]*im.width),int(uv[1]*im.height), "A")
    


#I got gemini to make this function because I would like to retain my will to live :3
def get_marching_squares_triangles(
    v_tl, v_tc, v_tr, 
    v_cl, v_cc, v_cr, 
    v_bl, v_bc, v_br, 
    size=1.0, offset=(0, 0)
):
    """
    Generates triangles for a single Marching Squares cell.
    
    Args:
        v_tl, v_tc, v_tr: Top row (bools)
        v_cl, v_cc, v_cr: Center row (bools)
        v_bl, v_bc, v_br: Bottom row (bools)
        size: The width/height of the square cell.
        offset: (x, y) tuple for the bottom-left corner of the cell.
        
    Returns:
        List of tuples, where each tuple contains three (x, y) vertex coordinates.
    """
    x, y = offset
    s = size
    mid = s / 2.0

    # 1. Define all possible vertex positions relative to the cell
    # Corners
    TL = (x, y + s)
    TR = (x + s, y + s)
    BR = (x + s, y)
    BL = (x, y)
    
    # Midpoints (Edges)
    MT = (x + mid, y + s)  # Mid-Top
    MR = (x + s, y + mid)  # Mid-Right
    MB = (x + mid, y)      # Mid-Bottom
    ML = (x, y + mid)      # Mid-Left
    
    # Center Point
    C = (x + mid, y + mid)

    # 2. Calculate the Case Index (4-bit value based on corners)
    # Binary: BL BR TR TL (Standard bit order)
    case_index = (int(v_tl) << 3) | (int(v_tr) << 2) | (int(v_br) << 1) | (int(v_bl) << 0)

    # 3. Lookup Table
    # Returns triangles as (A, B, C) in Counter-Clockwise winding order.
    # Note: v_cc (center bool) is used to resolve ambiguous cases 5 and 10.
    
    triangles = []

    if case_index == 0: # 0000: All empty
        pass

    elif case_index == 1: # 0001: BL only
        triangles = [(BL, MB, ML)]

    elif case_index == 2: # 0010: BR only
        triangles = [(BR, MR, MB)]

    elif case_index == 3: # 0011: Bottom half (BL, BR)
        triangles = [(BL, BR, MR), (BL, MR, ML)]

    elif case_index == 4: # 0100: TR only
        triangles = [(TR, MT, MR)]

    elif case_index == 5: # 0101: TR and BL (Saddle Case)
        if v_cc: # Connect through center
            triangles = [(C, MT, TR), (C, TR, MR), (C, MB, BL), (C, BL, ML)]
        else: # Separate corners
            triangles = [(BL, MB, ML), (TR, MT, MR)]

    elif case_index == 6: # 0110: Right half (TR, BR)
        triangles = [(BR, TR, MT), (BR, MT, MB)]

    elif case_index == 7: # 0111: All except TL
        triangles = [(BL, BR, TR), (BL, TR, MT), (BL, MT, ML)]

    elif case_index == 8: # 1000: TL only
        triangles = [(TL, ML, MT)]

    elif case_index == 9: # 1001: Left half (TL, BL)
        triangles = [(BL, MR, TL), (BL, MB, MR)] # Wait, corrected:
        triangles = [(BL, MB, MT), (BL, MT, TL)]

    elif case_index == 10: # 1010: TL and BR (Saddle Case)
        if v_cc: # Connect through center
            triangles = [(C, ML, TL), (C, TL, MT), (C, MR, BR), (C, BR, MB)]
        else: # Separate corners
            triangles = [(TL, ML, MT), (BR, MR, MB)]

    elif case_index == 11: # 1011: All except TR
        triangles = [(BL, BR, MR), (BL, MR, MT), (BL, MT, TL)]

    elif case_index == 12: # 1100: Top half (TL, TR)
        triangles = [(TL, TR, MR), (TL, MR, ML)]

    elif case_index == 13: # 1101: All except BR
        triangles = [(BL, MB, MR), (BL, MR, TR), (BL, TR, TL)]

    elif case_index == 14: # 1110: All except BL
        triangles = [(BR, TR, TL), (BR, TL, ML), (BR, ML, MB)]

    elif case_index == 15: # 1111: Full square
        triangles = [(BL, BR, TR), (BL, TR, TL)]

    return triangles

def ComputeMesh(im,seed):
    print(getByUV(im,seed))
    
    triangles = []
    threshold = int(255*0.5)
    turtle.tracer(64)
    cellsX = 32
    cellsY = int(cellsX*(im.width/im.height))
    cellsY = 32
    for x in range(cellsX-1):
        for y in range(cellsY-1):
            uv0 = (x/cellsX,y/cellsY) # Center
            uv1 = ((x+1)/cellsX,(y+0)/cellsY) # Center Left
            uv2 = ((x+0)/cellsX,(y+1)/cellsY) # Top Middle
            uv3 = ((x+1)/cellsX,(y+1)/cellsY) # Top left
            
            uv4 = ((x-1)/cellsX,(y-0)/cellsY) # Right middle
            uv5 = ((x-0)/cellsX,(y-1)/cellsY) # Middle bottom
            uv6 = ((x-1)/cellsX,(y-1)/cellsY) # Bottom Right
            
            uv7 = ((x-1)/cellsX,(y+1)/cellsY) # Top Right
            uv8 = ((x+1)/cellsX,(y-1)/cellsY) # Left Bottom
            
            
            
            
            v0 = getByUV(im,uv0) > threshold
            v1 = getByUV(im,uv1) > threshold
            v2 = getByUV(im,uv2) > threshold
            v3 = getByUV(im,uv3) > threshold
            v4 = getByUV(im,uv4) > threshold
            v5 = getByUV(im,uv5) > threshold
            v6 = getByUV(im,uv6) > threshold
            v7 = getByUV(im,uv7) > threshold
            v8 = getByUV(im,uv8) > threshold
            tris = get_marching_squares_triangles(
                v3, v2, v7,
                v1, v0, v4,
                v8, v5, v6, offset = (x/cellsX,y/cellsY),size =1/cellsX)
            

            
            
            for tri in tris:
                turtle.penup()
                for x1,y1, in tri:
                    turtle.goto(x1*im.width*0.5,y1*im.height*0.5)
                    turtle.pendown()
            
            
            
            
            
    
    """
    x,y = seed
    triangles = []
    tri = [seed]
    
    print(getByUV(im,seed)) 
    
    while x > 0 and getByUV(im,(x,y)) > 100:
        x -= (1/im.width)
        turtle.goto(int(x*im.width),int(y*im.height))
    tri.append((x,y))
    
    x,y = seed
    while y > 0 and getByUV(im,(x,y)) > 100:
        y -= (1/im.height)
        turtle.goto(int(x*im.width),int(y*im.height))
    tri.append((x,y))
    
    triangles.append(tri)
    """
    
        
    
    
        
    
    



if __name__ == "__main__": 
    im = img.image()
    im.load("hair-rgba.png")
    
    
    
    seed = (0.45,0.3)
    
    
    import turtle
    print(im.getPixel(0,0,"RGB"))
    turtle.colormode(255)
    
    """
    turtle.tracer(im.width)
    turtle.penup()
    scale = 0.5
    for x in range(0,im.width, 5):
        for y in range(0,im.height, 5):
            
            r,g,b,a = im.getPixel(x,y,"RGBA")
            if a > 0:
                turtle.goto(x*scale,(im.height-y)*scale)
                turtle.color(r,g,b)
                turtle.dot()
                
    turtle.goto(seed[0]*im.width*scale,(1-seed[1])*im.width*scale)
    turtle.color(255,0,0)
    turtle.dot()
    """
    
    turtle.tracer(1)
    ComputeMesh(im,seed)
    turtle.mainloop()
