#!/usr/bin/env python3
"""Generate animated chart video"""
import os

# Create frames with different chart states
for i in range(30):
    # Create image with animated bar
    bar_width = int(200 * (i / 30))
    
    # Use convert to create frame
    os.system(f'''convert -size 1280x720 xc:black \
        -fill "#4ecdc4" -draw "rectangle 200,{(720-bar_height)} 200+{bar_width},{720-100}" \
        -fill white -pointsize 48 -gravity center -annotate +0+0 "🎬 OpenClaw Analytics" \
        -fill "#f39c12" -pointsize 32 -gravity northwest -annotate +50+100 "Ventas: {i*3}%" \
        -fill "#3498db" -pointsize 32 -gravity northwest -annotate +50+150 "Usuarios: {i*5}%" \
        -fill "#9b59b6" -pointsize 32 -gravity northwest -annotate +50+200 "Crecimiento: {i*2}%" \
        frame_{i:03d}.png''')

print("Frames generated!")
