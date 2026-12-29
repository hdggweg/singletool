"""Consistent vector-style navigation icons, rasterized at 4x for high DPI."""
from functools import lru_cache
from PIL import Image,ImageDraw
import customtkinter as ctk
import theme

ICON_KEYS=('shutdown_page','shortcuts_page','hosts_page','speed_page','network_info_page','diagnostic_page','image_tools_page','qr_page','time_page','lottery_page')

def render_icon(key,size=96,color=None):
    image=Image.new('RGBA',(size,size),(0,0,0,0))
    draw=ImageDraw.Draw(image)
    scale=size/24;stroke=max(1,round(1.65*scale));color=color or theme.current()['icon']
    def box(points):return tuple(v*scale for v in points)
    def line(points):
        coords=[(x*scale,y*scale) for x,y in points]
        draw.line(coords,fill=color,width=stroke,joint='curve')
        radius=stroke/2
        for x,y in (coords[0],coords[-1]):draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill=color)
    def rectangle(bounds,radius=1):draw.rounded_rectangle(box(bounds),radius=radius*scale,outline=color,width=stroke)
    def circle(bounds):draw.ellipse(box(bounds),outline=color,width=stroke)
    if key=='shutdown_page':
        draw.arc(box((4,4,20,20)),start=305,end=595,fill=color,width=stroke)
        line([(12,2.5),(12,11)])
    elif key=='shortcuts_page':
        rectangle((2,5,22,19),2)
        for y in (9,12):
            for x in (6,10,14,18):draw.ellipse(box((x-.65,y-.65,x+.65,y+.65)),fill=color)
        line([(8,16),(16,16)])
    elif key=='hosts_page':
        line([(14,2.5),(5,2.5),(5,21.5),(19,21.5),(19,7.5),(14,2.5),(14,7.5),(19,7.5)])
        for y in (11,15,18):
            draw.ellipse(box((7,y-.5,8,y+.5)),fill=color)
            line([(10,y),(16,y)])
    elif key=='speed_page':
        draw.arc(box((3,4,21,22)),start=180,end=360,fill=color,width=stroke)
        line([(3,13),(3,18),(7,18)]);line([(21,13),(21,18),(17,18)])
        line([(12,16),(17,9)])
        draw.ellipse(box((10.5,14.5,13.5,17.5)),fill=color)
        for points in [[(6,9),(7,10)],[(12,6),(12,8)],[(18,9),(17,10)]]:line(points)
    elif key=='network_info_page':
        circle((2.5,2.5,21.5,21.5))
        draw.ellipse(box((7,2.5,17,21.5)),outline=color,width=stroke)
        line([(3,12),(21,12)])
        draw.arc(box((2,5,22,15)),start=15,end=165,fill=color,width=stroke)
    elif key=='diagnostic_page':
        rectangle((2.5,3,21.5,21),3)
        line([(5,13),(8,13),(10,7),(13,17),(15,11),(19,11)])
    elif key=='image_tools_page':
        rectangle((2.5,3,21.5,21),2)
        circle((6,6,10,10))
        line([(3,18),(8,13),(12,17),(16,11),(21,16)])
    elif key=='qr_page':
        for x,y in [(3,3),(15,3),(3,15)]:
            rectangle((x,y,x+6,y+6),.3)
            draw.rectangle(box((x+2.4,y+2.4,x+3.6,y+3.6)),fill=color)
        for bounds in [(15,15,17,17),(19,15,21,19),(15,19,19,21),(11,11,13,13),(19,11,21,13),(11,17,13,21)]:draw.rectangle(box(bounds),fill=color)
    elif key=='time_page':
        circle((2.5,2.5,21.5,21.5));line([(12,6),(12,12),(16,14)])
    elif key=='lottery_page':
        rectangle((3,3,21,21),4)
        for x,y in [(7,7),(17,7),(12,12),(7,17),(17,17)]:
            draw.ellipse(box((x-1.25,y-1.25,x+1.25,y+1.25)),fill=color)
    else:
        for x,y in [(4,4),(14,4),(4,14),(14,14)]:rectangle((x,y,x+6,y+6),1)
    return image

@lru_cache(maxsize=96)
def _cached_tool_icon(key,color):
    image=render_icon(key,color=color)
    return ctk.CTkImage(light_image=image,dark_image=image,size=(18,18))

def tool_icon(key,color=None):
    return _cached_tool_icon(key,color or theme.current()['icon'])
