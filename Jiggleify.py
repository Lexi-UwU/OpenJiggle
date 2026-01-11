
import img
import JiggleMesh

def getByUV(im, uv):
    # Clamp the x and y indices to be within [0, width-1] and [0, height-1]
    px = max(0, min(int(uv[0] * im.width), im.width - 1))
    py = max(0, min(int((1 - uv[1]) * im.height), im.height - 1))
    return im.getPixel(px, py, "A")
    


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

def get_marching_squares_edges(
    v_tl, v_tr, v_br, v_bl, v_cc, 
    size=1.0, offset=(0, 0)
):
    x, y = offset
    mid = size / 2.0
    
    # Midpoints of the edges
    MT = (x + mid, y + size) # Top
    MR = (x + size, y + mid) # Right
    MB = (x + mid, y)        # Bottom
    ML = (x, y + mid)        # Left
    C  = (x + mid, y + mid)  # Center

    case_index = (int(v_tl) << 3) | (int(v_tr) << 2) | (int(v_br) << 1) | (int(v_bl) << 0)

    edges = []

    # Cases based on standard Marching Squares segments
    if case_index in [1, 14]: # BL only OR all except BL
        edges = [(MB, ML)]
    elif case_index in [2, 13]: # BR only OR all except BR
        edges = [(MR, MB)]
    elif case_index in [3, 12]: # Bottom half OR Top half
        edges = [(ML, MR)]
    elif case_index in [4, 11]: # TR only OR all except TR
        edges = [(MT, MR)]
    elif case_index == 5: # Saddle Case 1
        if v_cc: edges = [(ML, MT), (MB, MR)]
        else:    edges = [(ML, MB), (MT, MR)]
    elif case_index in [6, 9]: # Right half OR Left half
        edges = [(MT, MB)]
    elif case_index in [7, 8]: # TL only OR all except TL
        edges = [(ML, MT)]
    elif case_index == 10: # Saddle Case 2
        if v_cc: edges = [(ML, MB), (MT, MR)]
        else:    edges = [(ML, MT), (MB, MR)]
        
    return edges


def ComputeSpanningMesh(im, cellsY=20):
    triangles = []
    threshold = int(255 * 0.5)
    s_y = 1.0 / cellsY
    
    previous_row = None

    for i in range(cellsY + 1):
        v = i * s_y
        left_u = -1.0
        right_u = -1.0
        
        # Scan from left to find first solid pixel
        for step in range(101):
            u_check = step / 100.0
            if getByUV(im, (u_check, v)) > threshold:
                left_u = u_check
                break
        
        # Scan from right to find last solid pixel
        for step in range(100, -1, -1):
            u_check = step / 100.0
            if getByUV(im, (u_check, v)) > threshold:
                right_u = u_check
                break

        current_row = None
        if left_u != -1 and right_u != -1:
            current_row = ((left_u, v), (right_u, v))

        # If we have a current row and a previous row, bridge them with triangles
        if current_row and previous_row:
            (L1, R1) = previous_row
            (L2, R2) = current_row
            
            # Triangle 1: Left-Bottom, Right-Bottom, Left-Top
            triangles.append((L1, R1, L2))
            # Triangle 2: Right-Bottom, Right-Top, Left-Top
            triangles.append((R1, R2, L2))
            
        previous_row = current_row

    return triangles

def ComputeMesh(im,seed):
    print(getByUV(im,seed))
    
    triangles = []
    threshold = int(255*0.5)
    turtle.tracer(64)
    cellsX = 8
    cellsY = cellsX
    s = 1/cellsX
    for x in range(cellsX-1):
        for y in range(cellsY-1):
            # 1. Calculate UVs for the 4 corners + center
            # Coordinates: u (horizontal), v (vertical)
            u, v = x * s, y * s
            
            # Corners (Standard Marching Squares)
            v_bl = getByUV(im, (u, v)) > threshold
            v_br = getByUV(im, (u + s, v)) > threshold
            v_tr = getByUV(im, (u + s, v + s)) > threshold
            v_tl = getByUV(im, (u, v + s)) > threshold
            
            # Center (Used for saddle cases 5 and 10)
            v_cc = getByUV(im, (u + s/2, v + s/2)) > threshold

            # 2. Get the triangles
            # Note: We pass the boolean values to the helper
            # We use the midpoint/edges based on the helper's expectations
            tris = get_marching_squares_triangles(
                v_tl, False, v_tr, # Top row (mid-top is handled inside)
                False, v_cc, False, # Mid row
                v_bl, False, v_br, # Bottom row
                size=s, offset=(u, v)
            )
            
            triangles.extend(tris)
    return triangles
            
            
            
            
            
    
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
    
    
    
    seed = (0.45,0.1)
    
    
    import turtle
    print(im.getPixel(0,0,"RGB"))
    turtle.colormode(255)
    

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

    
    turtle.tracer(1)
    tris = ComputeSpanningMesh(im,cellsY = 16)
    
    mesh = JiggleMesh.Mesh()
    mesh.setOrigin((seed[0],1-seed[1]))
    mesh.setTriangles(tris)
    mesh.addBindingPoint((seed[0],1-seed[1]))
    
    mesh.save("hair.jiggle")
    turtle.mainloop()
