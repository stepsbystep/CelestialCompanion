import pandas as pd
import io
import pytz
import matplotlib
from zoneinfo import ZoneInfo
import datetime as dt
from datetime import datetime as dtdt
from datetime import datetime, timedelta, timezone
import ephem
import re
import warnings

DaysOfTheWeek=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
ShortDaysOfTheWeek=['Mon','Tue','Wed','Thu','Fri','Sat','Sun']

def is_mobile() -> bool:
    headers = st.context.headers
    # Modern Chromium mobile browsers send "?1" for Sec-CH-UA-Mobile
    if headers.get("Sec-Ch-Ua-Mobile") == "?1":
        return True
    ua = headers.get("User-Agent", "").lower()
    return any(token in ua for token in ("mobile", "iphone", "android"))


def to_string(*args, **kwargs):
    output = io.StringIO()
    print(*args, file=output,end="", **kwargs)
    contents = output.getvalue()
    output.close()
    return contents

def dayOfTheWeekNum(lTimeZone):
    dw=LocalTimeNow(lTimeZone).isoweekday()
    if dw==7:
        dw=0
    return(dw)
 
def dayOfTheWeek(lTimeZone):
    return DaysOfTheWeek[dayOfTheWeekNum(lTimeZone)]

def dayOfTheWeek():
    return DaysOfTheWeek[dayOfTheWeekNum()]

def convertLocalTime(d,lTimeZone):
    try:
        tz_local = pytz.timezone(lTimeZone)
        lt=d.astimezone(tz_local)
    except:
        lt=d
    return(lt)   

def LocalTimeNow(lTimeZone):
    try:
        cDateTime=convertLocalTime(dtdt.now(pytz.timezone('UTC')), lTimeZone)
    except:
        cDateTime=dtdt.now()
    return(cDateTime)

    
def Celestial(lTimeZone, lat=0, long=0):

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
        
    # compute next and previous risings and settings relative to 5 am local time
    LTN=LocalTimeNow(lTimeZone)
    localMorning=datetime(LTN.year,LTN.month,LTN.day,5)
        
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
    CelObjs=[sun,moon,mercury,venus,mars,jupiter,saturn,uranus,neptune,pluto]
    CelNames=['Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto']

    Celestial=pd.DataFrame(columns=['Rising Time', 'Setting Time', 'Position', 'Azimuth', 'Altitude'], index=CelNames)
    for cob in CelObjs:
        
        # get rising and setting times
        # next line questionable
        #LOC.date = localMorning
        LOC.date=LTN - timedelta(hours=4)
        cob.compute(LOC)
        rTime=LOC.next_rising(cob)
        sTime=LOC.next_setting(cob)
        
        if rTime> sTime:
            rTime=LOC.previous_rising(cob)
        # move from ephem time to datetime time
        # set naive time to utc timezone, then convert to local
        risingTime=rTime.datetime().replace(tzinfo=timezone.utc)
        settingTime=sTime.datetime().replace(tzinfo=timezone.utc)
        risingTime=convertLocalTime(risingTime, lTimeZone) 
        settingTime=convertLocalTime(settingTime, lTimeZone)
        pos=(LocalTimeNow(lTimeZone)-risingTime)/(settingTime-risingTime)
        if pos <0: 
            pos=0
        elif pos>= 1:
            pos=.995           
        
        # get azmith and elevation -- get rising and setting times based on "now" four hours earlier
        # this allows the progress indicator to be full for four hours after object setting
        LOC.date = LTN 
        cob.compute(LOC)
        azideg=cob.az        
        azimuth=re.findall(r"(\d+):", to_string(azideg))[0]+u"\u00b0"
        altdeg=cob.alt
        altitude=re.findall(r"(-?\d+):", to_string(altdeg))[0]+u"\u00b0"
        Celestial.loc[cob.name]=pd.Series({
                            'Rising Time': risingTime,
                            'Setting Time': settingTime,
                            'Position' : pos,
                            'Azimuth' : azimuth,
                            'Altitude' : altitude,
                            } )
    return(Celestial)
    

## to display in streamlit: https://docs.streamlit.io/library/api-reference/charts/st.pyplot
def plotMoonPhase(lTimeZone, lat=0, long=0):
    import numpy as np
    from matplotlib import pyplot as plt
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
    plt.rcParams["figure.figsize"] = [7.00, 3.50]
    plt.rcParams["figure.autolayout"] = True
    
    im = streamReadIm('images/'+"Moon_Phase_Diagram.gif")
    fig, ax = plt.subplots()
    im = ax.imshow(im, extent=[-150, 230,-150, 150])
    x = np.array(range(38, 50))
    rad=120
    siz=60
    moonPos = plt.Circle((sin(phase)*rad, cos(phase)*rad), siz, edgecolor="orange", linewidth=3, alpha=.5, fill=False, clip_on=False)
    ax.add_patch(moonPos)
    d=dtdt.now()
    nextFullDate=to_string(f"{DaysOfTheWeek[nextFullMoon.datetime().isoweekday()]}, {nextFullMoon.datetime().strftime('%B')} {nextFullMoon.datetime().day}")
    nextNewDate=to_string(f"{DaysOfTheWeek[nextNewMoon.datetime().isoweekday()]}, {nextNewMoon.datetime().strftime('%B')} {nextNewMoon.datetime().day}")
    ax.text(65, -33, nextNewDate, fontsize=8)
    ax.text(-160, -33, nextFullDate, fontsize=8)
    ax.plot(sin(phase)*x, cos(phase)*x, ls='solid', linewidth=7, color='orange', alpha=1)
    plt.axis('off')
    return(fig)    

# hovertext
# https://mplcursors.readthedocs.io/en/stable/
# https://github.com/anntzer/mplcursors/issues/23
from math import pi, sin, cos
def getXY(az, alt):
    R=0.5*pi+alt
    return((sin(pi+az)*R, cos(pi+az)*R))

def sCircle( xyLoc, radius, color, label=""):
        from matplotlib.patches import Polygon        
        import numpy as np
        th = np.linspace(0, 2 * np.pi, 100)
        pC=Polygon(radius * np.c_[np.cos(th), np.sin(th)] + np.array(xyLoc), closed=True, color=color, 
                label=label)
        return(pC)
    
def rCircle( xyLoc, radius, edgecolor, label=""):
        from matplotlib.patches import Polygon        
        import numpy as np
        th = np.linspace(0, 2 * np.pi, 100)
        pC=Polygon(radius * np.c_[np.cos(th), np.sin(th)] + np.array(xyLoc), closed=True,  
                   edgecolor=edgecolor, fill=False, label=label)
        return(pC)

def CelestialPicture(lTimeZone, lat=0, long=0):
    import matplotlib.pyplot as plt,numpy as np
    from math import pi, tan
    import ephem
    #import mplcursors
    #%matplotlib inline
    #%matplotlib widget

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
    CelObjs=[sun,moon,mercury,venus,mars,jupiter,saturn, uranus, neptune,pluto]
    CelNames=['Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn', 'Uranus', 'Neptune','Pluto']
    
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
    xr=[-xfac*pi,xfac*pi]
    yr=[-xfac*pi,xfac*pi]

    zLeg=[0.02, 0.22, 0.41, 0.61, 0.80]
    legX=[]
    for z in zLeg:
        legX.append(z*xr[1]+(1-z)*xr[0])
    legY=[.85*yr[0], .95*yr[0]]
    
    legendLocs={'Sun': (legX[0],legY[0]),'Moon': (legX[0],legY[1]),'Mercury': (legX[1],legY[0]),'Venus': (legX[1],legY[1]),'Mars': (legX[2],legY[0]),'Jupiter': (legX[2],legY[1]),'Saturn': (legX[3],legY[0]), 'Uranus': (legX[3],legY[1]), 'Neptune': (legX[4],legY[0]),'Pluto': (legX[4],legY[1])}

    legendColorsDay={'Sun': 'black','Moon': 'black','Mercury': 'black','Venus': 'black','Mars': 'black','Jupiter': 'black','Saturn': 'black', 'Uranus': 'black', 'Neptune': 'black','Pluto': 'black'}
    legendColorsNight={'Sun': 'black','Moon': 'black','Mercury': 'red','Venus': 'black','Mars': 'red','Jupiter': 'red','Saturn': 'red', 'Uranus': 'black', 'Neptune': 'black','Pluto': 'black'}
    
    # memory issues: https://stackoverflow.com/questions/28757348/how-to-clear-memory-completely-of-all-matplotlib-plots
    from matplotlib.figure import Figure
    fig = Figure(figsize=(5.0,5.0))
    ax = fig.subplots()   
    ax.set_xlim(xr)
    ax.set_ylim(yr)

    #plt.close(999)
    #fig, ax = plt.subplots(num=999,clear=True)
        
    if 1==1:
        nx, ny = 50.,50.
        xgrid, ygrid = np.mgrid[xr[0]:xr[1]:(xr[1]-xr[0])/nx,yr[0]:yr[1]:(yr[1]-yr[0])/ny]
        im = xgrid*0 + np.nan
        cmap = plt.cm.Blues
        cmap.set_bad('white')

        # set up chart
        plt.imshow(im.T, cmap=cmap, extent=xr+yr, vmin=0, vmax=1)
        
        from matplotlib.colors import Normalize
        norm = Normalize(0, 1)
        circle0 = sCircle((0, 0), .49*pi, color='black', label='Not visible in daytime because below the horizon')
        circle1 = sCircle((0, 0), 0.025*pi, color='r', label='origin')
        circle2 = rCircle((0, 0),.5*pi, edgecolor='r', label='This is the horizon')
        # https://stackoverflow.com/questions/51020192/circle-plot-with-color-bar
        circle2a = sCircle((0, 0), pi, color=cmap(norm(darkness)), label='This is the total vertical, looking straight up')
        if darkness < .75:
            circle3 = rCircle((0, 0),pi, edgecolor='r', label='This is the total vertical, looking straight up')
        else:
            circle3 = rCircle((0, 0),pi, edgecolor='black', label='This is the total vertical, looking straight up')

        ax.add_patch(circle2a)
        ax.add_patch(circle0)
        ax.add_patch(circle1)
        ax.add_patch(circle2)
        ax.add_patch(circle3)

        # set celestial objects
        doLegend=True
        from matplotlib.offsetbox import OffsetImage, AnnotationBbox
        LOC.date=ephem.Date(datetime.utcnow())
        zoomMag=1.5
        cobZoom={'Sun': 0.15,'Moon': 0.10,'Mercury': 0.10,'Venus': 0.10,'Mars': 0.03,'Jupiter': 0.15,'Saturn': 0.10, 'Uranus': 0.08, 'Neptune': 0.08,'Pluto': 0.075}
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
            #imtest = plt.imread('images/'+fName+'.png')
            imtest = streamReadIm('images/'+fName+'.png')
            soi = OffsetImage(imtest, zoom = zoomMag*cobZoom[cob.name])
            # set celestial object on chart 
            sbox = AnnotationBbox(soi, (xy[0], xy[1]), frameon=False, label=cob.name)   
            ax.add_artist(sbox)
            # set legend
            if doLegend==True:
                soi = OffsetImage(imtest, zoom = zoomMag*0.4*cobZoom[cob.name])
                sbox = AnnotationBbox(soi, legendLocs[cob.name], frameon=False, label=cob.name)   
                ax.add_artist(sbox)
                if darkness < .75:
                    tColor=legendColorsDay[cob.name]
                else: 
                    tColor=legendColorsNight[cob.name]
                ax.annotate(cob.name, legendLocs[cob.name], xytext=((7,-4)), textcoords='offset points', color=tColor, fontsize=10)

        #cursor = mplcursors.cursor(ax.patches, hover=2) #mplcursors.HoverMode.Transient)
        #cursor.connect('add', lambda sel: sel.annotation.set(text=sel.artist.get_label()))
        #cursor2 = mplcursors.cursor(ax.artists, hover=2) #mplcursors.HoverMode.Transient)
        #`cursor2.connect('add', lambda sel: sel.annotation.set(text=sel.artist.get_label()))
        if darkness < .75:
            ax.annotate("South", xy=(0, xfac*pi-0.2), xytext=((0-0.375,xfac*pi-0.2)), color='black', weight='bold') 
        else: 
            ax.annotate("South", xy=(0, xfac*pi-0.2), xytext=((0-0.375,xfac*pi-0.2)), color='red', weight='bold') 
        #ax.annotate(f"rel: {relRise}, d: {darkness}", xy=(-pi, xfac*pi-0.2), xytext=((-pi+0.5,xfac*pi-0.2)), color='black') 
        #plt.axis('off')
        import numpy as np
        np.vectorize(lambda ax:ax.axis('off'))(ax)
        return(fig)
        #plt.show()
        

import streamlit as st
@st.cache_resource
def streamReadIm(fileLoc):
    import matplotlib.pyplot as plt
    return plt.imread(fileLoc)

