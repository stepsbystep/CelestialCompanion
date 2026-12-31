import pandas as pd
import io
import pytz
#import matplotlib
from zoneinfo import ZoneInfo
import datetime as dt
from datetime import datetime as dtdt
from datetime import datetime, timedelta, timezone
import ephem
import re
import warnings
import drawsvg as dw
from Celestial_fns import *


   

## to display in streamlit: https://docs.streamlit.io/library/api-reference/charts/st.pyplot
def plotMoonPhase(lTimeZone, lat=0, long=0):
    import numpy as np
    #from matplotlib import pyplot as plt
    from math import sin, cos, pi
    from datetime import datetime, timedelta, timezone
    
    if lat != 0:
        LOC = ephem.Observer()
        try:
            LOC.lon = to_string(long)
            LOC.lat = to_string(lat)
        except:
            LOC = ephem.city("Chicago")
    else:
        LOC = ephem.city("Chicago")
    
    lastNewMoon=ephem.previous_new_moon(LOC.date)
    nextNewMoon=ephem.next_new_moon(LOC.date)
    nextFullMoon=ephem.next_full_moon(LOC.date)
    decPhase=(LOC.date-lastNewMoon)/(nextNewMoon-lastNewMoon)
    phase=(-decPhase+.25)*2*pi

    canvas = dw.Drawing(700, 600, origin='center')

    background=dw.Rectangle(-400, -300, 800, 600, fill='white', stroke='none')
    canvas.append(background)

    im=dw.Image(-238, -300, 600, 600, path='images/Moon_Phase_Diagram.gif', data=None,
        embed=True, mime_type=None)
    canvas.append(im)
    
    rad=200
    siz=90

    #moonPos = plt.Circle((sin(phase)*rad, cos(phase)*rad), siz, edgecolor="orange", 
    # linewidth=3, alpha=.5, fill=False, clip_on=False)
    moonPos = dw.Circle(cx=sin(phase)*rad, cy=-cos(phase)*rad, r=siz, stroke="orange", 
                stroke_width=8, fill='none', stroke_opacity=.5)
    canvas.append(moonPos)

    pointer=dw.Line(sin(phase)*55, -cos(phase)*55, sin(phase)*100, -cos(phase)*100, stroke='orange', stroke_width=20)
    canvas.append(pointer)
    
    # for alignment with image
    #pointer2=dw.Line(sin(phase)*0, -cos(phase)*0, sin(phase)*100, -cos(phase)*100, stroke='orange', stroke_width=4)
    #canvas.append(pointer2)
    
    d=dtdt.now()
    nextFullDate=to_string(f"{DaysOfTheWeek[nextFullMoon.datetime().isoweekday()]}, {nextFullMoon.datetime().strftime('%B')} {nextFullMoon.datetime().day}")
    nextNewDate=to_string(f"{DaysOfTheWeek[nextNewMoon.datetime().isoweekday()]}, {nextNewMoon.datetime().strftime('%B')} {nextNewMoon.datetime().day}")
    canvas.append(dw.Text(nextNewDate, x=50, y=60, font_size=20))
    canvas.append(dw.Text(nextFullDate, x=-210, y=60,  font_size=20))
    return canvas.as_svg()    


from math import pi, sin, cos
def getXY(az, alt):
    R=0.5*pi+alt
    return((sin(pi+az)*R, cos(pi+az)*R))

def sCircle( xyLoc, radius, color, label=""):
    pC = dw.Circle(cx=xyLoc[0], cy=xyLoc[1], r=radius, stroke=color, 
                stroke_width=8, fill=color, stroke_opacity=1)
    if label=="":
        return pC
    else:
        return addLabel(pC,label)
    
def rCircle( xyLoc, radius, edgecolor, label="", stroke_width=3):
    pC = dw.Circle(cx=xyLoc[0], cy=xyLoc[1], r=radius, stroke=edgecolor, 
                stroke_width=stroke_width, fill='none', stroke_opacity=1)
    if label=="":
        return pC
    else:
        return addLabel(pC,label)

def addLabel(obj,hoverLabel):
    bundle = dw.Group(class_='interactive-item', data_tooltip=hoverLabel)
    bundle.append(obj)
    return bundle
    

def CelestialPicture(lTimeZone, lat=0, long=0):
    
    import matplotlib.pyplot as plt,numpy as np
    from math import pi, tan
    import ephem

    cWidth=700
    cHeight=650

    if lat != 0:
        LOC = ephem.Observer()
        try:
            LOC.lon = to_string(long)
            LOC.lat = to_string(lat)
        except:
            LOC = ephem.city("Chicago")
    else:
        LOC = ephem.city("Chicago")

    # LOC must be set with lat and long!
    LTN=dtdt.now()  #LocalTimeNow(lTimeZone)
    localMorning=datetime(LTN.year,LTN.month,LTN.day,5)
    
    sun = ephem.Sun()
    moon = ephem.Moon()
    LOC.date = ephem.Date(datetime.utcnow()) 
    sun.compute(LOC)
    rTime=LOC.next_rising(sun)
    sTime=LOC.next_setting(sun)
    if rTime> sTime:
        rTime=LOC.previous_rising(sun)
    
    sun = ephem.Sun()
    moon = ephem.Moon()
    mars= ephem.Mars()
    venus= ephem.Venus()
    mercury=ephem.Mercury()
    jupiter=ephem.Jupiter()
    saturn=ephem.Saturn()
    uranus=ephem.Uranus()
    neptune=ephem.Neptune()
    pluto=ephem.Pluto()
    CelObjs=[sun,moon,mercury,venus,jupiter,mars, saturn, uranus, neptune,pluto]
    CelNames=['Sun','Moon','Mercury','Venus','Jupiter','Mars','Saturn', 'Uranus', 'Neptune','Pluto']
    
    # sun rising and setting
    LOC.date=rTime
    sun.compute(LOC)
    risingAz=sun.az
    risingAlt=sun.alt
    #print(sun.az, sun.alt)
    LOC.date=sTime
    sun.compute(LOC)
    settingAz=sun.az
    settingAlt=sun.alt
    #print(sun.az, sun.alt)
            
    # relative darkness
    riseFrac=(ephem.Date(datetime.utcnow())-rTime)/(sTime-rTime)
    relRise0=abs(riseFrac-0.5)
    relRise=min(1.1, 2*relRise0)/1.1
    darkness=relRise**2
    #print(riseFrac,relRise,darkness)
        
    xfac=1.01
    xr=[-xfac*cWidth/2,xfac*cWidth/2]
    yr=[xfac*cHeight/2,-xfac*cHeight/2]

    zLeg=[0.02, 0.22, 0.41, 0.61, 0.80]
    legX=[]
    for z in zLeg:
        legX.append(z*xr[1]+(1-z)*xr[0])
    legY=[.85*yr[0], .95*yr[0]]
    
    legendLocs={'Sun': (legX[0],legY[0]),'Moon': (legX[0],legY[1]),'Mercury': (legX[1],legY[0]),'Venus': (legX[1],legY[1]),'Mars': (legX[2],legY[0]),'Jupiter': (legX[2],legY[1]),'Saturn': (legX[3],legY[0]), 'Uranus': (legX[3],legY[1]), 'Neptune': (legX[4],legY[0]),'Pluto': (legX[4],legY[1])}

    legendColorsDay={'Sun': 'black','Moon': 'black','Mercury': 'black','Venus': 'black','Mars': 'black','Jupiter': 'black','Saturn': 'black', 'Uranus': 'black', 'Neptune': 'black','Pluto': 'black'}
    legendColorsNight={'Sun': 'black','Moon': 'black','Mercury': 'red','Venus': 'black','Mars': 'red','Jupiter': 'red','Saturn': 'red', 'Uranus': 'black', 'Neptune': 'black','Pluto': 'black'}
    
    canvas = dw.Drawing(cWidth, cHeight, origin='center')

    background=dw.Rectangle(-cWidth/2, -cHeight/2, cWidth, cHeight, fill='white', stroke='none')
    canvas.append(background)
        
    nx, ny = 50.,50.
    cmap = plt.cm.Blues
    cmap.set_bad('white')

    from matplotlib.colors import Normalize
    norm = Normalize(0, 1)
    r=cHeight/2*.98
    circle0 = sCircle((0, 0), 0.025*r, color='red', label='origin')
    circle1 = sCircle((0, 0), .48*r, color='black', label='Not visible in daytime because below the horizon')
    circle2 = rCircle((0, 0),.5*r, edgecolor='red', label='This is the horizon', stroke_width=5)
    # https://stackoverflow.com/questions/51020192/circle-plot-with-color-bar
    #circle2a = sCircle((0, 0), .97*r, color=cmap(norm(darkness)), label='The is the region of daytime visibility')
    if darkness < .75:
        circle2a = sCircle((0, 0), .98*r, color="#7d7df8", label='The is the region of daytime visibility')
        circle3 = rCircle((0, 0),  r, edgecolor='blue', stroke_width=8,
            label='This is the total vertical, looking straight up')
    else:
        circle2a = sCircle((0, 0), .98*r, color='#3333aa', label='The is the region of daytime visibility')
        circle3 = rCircle((0, 0), r, edgecolor='black', stroke_width=8,
            label='This is the total vertical, looking straight up')

    canvas.append(circle3)
    canvas.append(circle2a)
    canvas.append(circle2)
    canvas.append(circle1)
    canvas.append(circle0)



    # set celestial objects
    doLegend=True
    LOC.date=ephem.Date(datetime.utcnow())
    zoomMag=1000
    cobZoom={'Sun': 0.15,'Moon': 0.10,'Mercury': 0.06,'Venus': 0.10,'Mars': 0.07,'Jupiter': 0.15,'Saturn': 0.15, 'Uranus': 0.08, 'Neptune': 0.08,'Pluto': 0.075}
    moonPhasesSuf=['new','XC','FQ','XG','full','WG','3Q','WC']
    for cob in CelObjs:
        # curren positions
        cob.compute(LOC)
        xy=getXY(cob.az, cob.alt)
        if cob.name!='Moon':
            fName=cob.name
        else:
            lastNewMoon=ephem.previous_new_moon(LOC.date)
            nextNewMoon=ephem.next_new_moon(LOC.date)
            nextFullMoon=ephem.next_full_moon(LOC.date)
            decPhase=(LOC.date-lastNewMoon)/(nextNewMoon-lastNewMoon)
            numPhase=int(decPhase*7.999)
            fName='Moon-'+moonPhasesSuf[numPhase]
        mag=zoomMag*cobZoom[cob.name]
        im=dw.Image(xy[0]*cWidth/6.5-mag/2, -xy[1]*cHeight/6.5-mag/2, mag, mag, path=f'images/{fName}.png', data=None, 
                embed=True, mime_type=None)
        im=addLabel(im,cob.name)
        canvas.append(im)
        # set legend
        if doLegend==True:
            if darkness < .75:
                tColor=legendColorsDay[cob.name]
            else: 
                tColor=legendColorsNight[cob.name]
            
            xy=legendLocs[cob.name]
            text=dw.Text(cob.name, x=xy[0]+55, y=xy[1], font_size=16, stroke=tColor)
            canvas.append(text)
            mag=50
            im=dw.Image(xy[0], xy[1]-30, mag, mag, path=f'images/{fName}.png', data=None, 
                embed=True, mime_type=None)
            canvas.append(im)

    if darkness < .75:
        title=dw.Text("South", x=0, y=-cHeight/2+30, center=True, stroke='black', fill='red', stroke_width=0.5,
                      font_size=36, font_weight='bold') 
    else: 
        title=dw.Text("South", x=0, y=-cHeight/2+30, center=True, stroke='black', fill='red', stroke_width=0.5,
                      font_size=36, font_weight='bold') 
    canvas.append(title)
    return canvas.as_svg()
        

def jsHtmlCssHover(canvas):
    html_wrapper = f"""
    <style>
    body {{
        margin: 0;
        font-family: sans-serif;
        -webkit-user-select: none;
        user-select: none;
        -webkit-touch-callout: none;
    }}
    svg {{
        touch-action: auto;
        max-width: 100%;
        height: auto;
        display: block;
        margin: 0 auto;
    }}
    svg image {{
        pointer-events: none;
    }}
    .interactive-item {{
        cursor: pointer;
    }}
    .interactive-item:has(image) {{
        pointer-events: bounding-box;
    }}
    #custom-tooltip {{
        position: fixed;
        display: none;
        background: rgba(20, 20, 20, 0.92);
        color: #fff;
        padding: 6px 10px;
        border-radius: 6px;
        font-size: 13px;
        pointer-events: none;
        z-index: 9999;
        box-shadow: 0 2px 6px rgba(0,0,0,0.25);
        max-width: 220px;
    }}
    </style>

    {canvas}
    <div id="custom-tooltip"></div>

    <script>
    const tooltip = document.getElementById('custom-tooltip');
    const items = document.querySelectorAll('.interactive-item');

    function showTooltip(clientX, clientY, text) {{
        tooltip.textContent = text;
        tooltip.style.display = 'block';
        tooltip.style.left = (clientX + 12) + 'px';
        tooltip.style.top = (clientY - 28) + 'px';
    }}

    function hideTooltip() {{
        tooltip.style.display = 'none';
    }}

    items.forEach(item => {{
        const text = item.getAttribute('data-tooltip');
        let startX = 0, startY = 0, isDragging = false;

        // Desktop hover
        item.addEventListener('mousemove', (e) => showTooltip(e.clientX, e.clientY, text));
        item.addEventListener('mouseleave', hideTooltip);

        // Mobile: Record touch start without blocking scroll or pinch-zoom
        item.addEventListener('touchstart', (e) => {{
        if (e.touches.length > 1) {{
            isDragging = true;
            return;
        }}
        isDragging = false;
        startX = e.touches[0].clientX;
        startY = e.touches[0].clientY;
        }}, {{ passive: true }});

        // Mobile: If finger moves more than 8px, treat it as panning/scrolling
        item.addEventListener('touchmove', (e) => {{
        if (e.touches.length > 1) {{
            isDragging = true;
            return;
        }}
        const dx = Math.abs(e.touches[0].clientX - startX);
        const dy = Math.abs(e.touches[0].clientY - startY);
        if (dx > 8 || dy > 8) {{
            isDragging = true;
            hideTooltip();
        }}
        }}, {{ passive: true }});

        // Mobile: Only show tooltip on a clean stationary tap
        item.addEventListener('touchend', (e) => {{
        if (!isDragging && e.changedTouches.length === 1) {{
            e.stopPropagation();
            const touch = e.changedTouches[0];
            showTooltip(touch.clientX, touch.clientY, text);
        }}
        }});
    }});

    // Dismiss tooltip when tapping empty space
    document.addEventListener('touchend', (e) => {{
        if (!e.target.closest('.interactive-item')) {{
        hideTooltip();
        }}
    }});
    </script>

    """
    return html_wrapper
