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
from geopy.geocoders import Nominatim
import warnings
from Celestial_fns import *
from Celestial_location import *
from Celestial_NewImages import *
sss=st.session_state

DaysOfTheWeek=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
ShortDaysOfTheWeek=['Mon','Tue','Wed','Thu','Fri','Sat','Sun']

import streamlit as st
import time
#from streamlit_javascript import st_javascript
from streamlit_js_eval import get_geolocation
    
# Get the user's browser timezone string (e.g., "America/Chicago")
localTimeZone = st.context.timezone

#localTimeZone = st_javascript("""await (async () => {
#        const userTimezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
#        console.log(userTimezone)
#        return userTimezone
#        })().then(returnValue => returnValue)""")


st.markdown(
    """
        <style>
            .appview-container .main .block-container {{
                padding-top: {padding_top}rem;
                padding-bottom: {padding_bottom}rem;
                }}

        </style>""".format(
        padding_top=0, padding_bottom=20
        ),
    unsafe_allow_html=True,
    )


import contextlib
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    with contextlib.suppress(TypeError):
        try:
            location=get_geolocation()
            localLat=to_string(location['coords']['latitude'])
            localLong=to_string(location['coords']['longitude'])
        except:
            localLat=None
            localLong=None


# check city in case app is traveling
sss.localCity=getCity(localLat,localLong)

print(f'lat {localLat} long {localLong} city {sss.localCity}')

st.title("Celestial Companion", anchor=False)

placeholderTime=st.empty()
@st.fragment(run_every="1s")
def subHeaderWithTime():
    # check city
    #localCity=getCity(localLat,localLong)
    with placeholderTime.container():
        #with COLB1:
        d=LocalTimeNow(localTimeZone)
        if sss.localCity not in [None, 'not located']:
            #if not is_mobile():
            if True:
                st.subheader(f"{sss.localCity}, {DaysOfTheWeek[dayOfTheWeekNum(localTimeZone)]}, {d.strftime('%B')} {d.day}, {d.strftime('%H:%M:%S')}", anchor=False)
            #else:
            #    st.markdown("{###sss.localCity}<br>{DaysOfTheWeek[dayOfTheWeekNum(localTimeZone)]}, {d.strftime('%B')} {d.day}, {d.strftime('%H:%M:%S')}", unsafe_allow_html=True)
            #    #st.subheader(f"{sss.localCity}")
            #    #st.subheader(f"{DaysOfTheWeek[dayOfTheWeekNum(localTimeZone)]}, {d.strftime('%B')} {d.day}, {d.strftime('%H:%M:%S')}", anchor=False)
        else:
            st.subheader(f"{DaysOfTheWeek[dayOfTheWeekNum(localTimeZone)]}, {d.strftime('%B')} {d.day}, {d.strftime('%H:%M:%S')}", anchor=False)

subHeaderWithTime()

TAB1, TAB2, TAB3, TAB4, TAB5 = st.tabs(["Celestial Globe", "Moon Phases", "Table", "Why", "About"])


firstIt=True
lastMinute=-99
with TAB3:
                
    #if TAB3.open:
    @st.fragment(run_every="60s")
    def CelestialTable():
        #with placeholder3.container():
            st.write('''<style>
            [data-testid="column"] {
                width: calc(16.6666% - 1rem) !important;
                flex: 1 1 calc(16.6666% - 1rem) !important;
                min-width: calc(16.6666% - 1rem) !important;
            }
            </style>''', unsafe_allow_html=True)

            d2=LocalTimeNow(localTimeZone)
            COLZ=[.20,.15,.20,.15,.15,.15]
            COL1, COL2, COL3, COL4, COL5, COL6 = st.columns(COLZ)
            if 1 == 1:
                with COL1:
                    st.markdown("**Celestial Object**")
                with COL2:
                    st.markdown("**Rising Time**")
                with COL3:
                    st.markdown(f"<div style='text-align: center'> . <b>transit progress</b> . </div>",unsafe_allow_html=True)
                with COL4:
                    st.markdown("**Setting Time**")
                with COL5:
                    deg=u"\u00b0"
                    helpText="Azimuth is the clockwise position in degress from North. Azimuth is updated every 5 minutes. Directions correspond to azimuth as follows: East=90"+deg+", South=180"+deg+", West=270"+deg+", and North=360"+deg+" and 0"+deg+". A celestial body has azmith while risen and after setting."
                    st.markdown("**Azimuth**", help=helpText)              
                with COL6:
                    helpTextAlt="Altitude is the elevation in degress relative to the horizon. Negative altitude indicates objects that have set. Altitude is updated every 5 minutes."
                    st.markdown("**Altitude**",help=helpTextAlt)

            for cob in Celestial(localTimeZone, localLat, localLong).iterrows():
                COL1, COL2, COL3, COL4, COL5, COL6 = st.columns(COLZ)
                with COL1:
                    st.markdown(f"**{cob[0]}**")
                with COL2:
                    st.markdown(f"{ShortDaysOfTheWeek[cob[1]['Rising Time'].weekday()]} {cob[1]['Rising Time'].strftime('%H:%M')}")
                with COL3:
                    st.progress(cob[1]['Position'])
                with COL4:
                    st.markdown(f"{ShortDaysOfTheWeek[cob[1]['Setting Time'].weekday()]} {cob[1]['Setting Time'].strftime('%H:%M')}")  
                with COL5:
                    st.markdown(f"<div style='text-align: center'>{cob[1]['Azimuth']}</div>",unsafe_allow_html=True)
                with COL6:
                    st.markdown(f"<div style='text-align: center'>{cob[1]['Altitude']}</div>",unsafe_allow_html=True)
            st.divider()
            with st.expander("For more information this table of celestial objects click here ..."):
                st.markdown(f"This is a table of the rising and setting times and the relative position in transit of the Sun, Moon, the planets, and the dwarf planet Pluto. The progress indicator for each celestial body indicates its relative transit from rising to setting as of {d2.strftime('%H:%M')}. Positions update on the quarter hour. Times are for your location if you give permission for the app to read your position, or for Chicago otherwise.")
                st.markdown(f"All times reported for the {localTimeZone} timezone ([IANA](https://www.iana.org/time-zones) classification) and are based on the browser-obtained position of {localLat} degrees latitude and {localLong} degress logitude, or if permission was not granted, location in Chicago is assumed.")

    CelestialTable()

with TAB2:

    st.header("Current Phase of the Moon", anchor=False)
    canvas=plotMoonPhase(localTimeZone, localLat, localLong)
    html_payload = f"""
    <div style="display:flex; justify-content:center;">
    {canvas.as_svg()}
    </div>
    """
    st.iframe(html_payload)
    st.markdown("Dates are for the next new and full moons. The orange line and circle indicate the current moon phase. Illustration credit Wikipedia: Andonee - Own work [CC BY-SA 4.0](htps://commons.wikimedia.org/w/index.php?curid=38635547)")


with TAB1:

    #if TAB1.open:
    @st.fragment(run_every="60s")
    def CelestialGlobe():
        CP=CelestialPicture(localTimeZone, localLat, localLong)
        html_payload = f"""
        <div style="display:flex; justify-content:center;">
        {CP.as_svg()}
        </div>
        """
        st.iframe(html_payload)
        deg=u"\u00b0"
        with st.expander("For more information this chart of celestial objects click here ..."):
            st.markdown(f"This chart shows the celestial objects oriented as an observer facing South would see them. Objects rise to East, which is on the left side of the chart, and set in the West, which is the right side of the chart. The South is at the top of the chart and North is at the bottom.")
            st.markdown(f"An object's position is determined by its azimuth and altitude. Azimuths and altitudes for all charted celestial objects are shown on the main page of this app.") 
            st.markdown(f"An object's azimuth is the angle moving to the object clockwise from North at the bottom of the chart.") 
            st.markdown(f"An object's elevation is represented relative to the horizon, which is represented as the red ring surrounding the black central area of the chart. Objects above the horizon are shown in the region between the horizon ring and the outer red ring representing 90"+deg+" elevation. Objects that are below the horizon and cannot be seen are in the black area. Ninty degrees negative elevation is the dead center of the chart, in red.")
            st.markdown(f"The region between the two red rings corresponds to the visible sky. This region is shown in light blue during the day and dark blue at night. Around sunrise and sunset intermediate colors are shown.")
    CelestialGlobe()
    #with st.expander("To update location ..."):
        #blRez=st.button("Update location", disabled=False, key=11, type="primary", on_click=Location_Update) 
        #btRez=st.button("Update date and or time", disabled=False, key=22, type="primary", on_click=DT_Update) 
        #if blRez:
        #    viz="visible"
        #else:
        #    viz="collapsed"
        #st.text_input("Enter new location for Celestical Companion.", label_visibility="visible")
    #with st.expander("To update date or time ..."):
        #btRez=st.button("Update Date or Time", disabled=False, key=222, type="primary", on_click=DT_Update) 
        #btRez=st.button("Update date and or time", disabled=False, key=22, type="primary", on_click=DT_Update) 
        #if btRez:
        #    vizd="visible"
        #else:
        #    vizd="collapsed"
        #colE1, colE2 = st.columns([.5,.5])
        #with colE1:
        #    newDate=LocalTimeNow(localTimeZone)
        #    st.date_input("Enter new date", value=newDate, help=None, on_change=None, args=None, kwargs=None, format="YYYY/MM/DD", disabled=False, label_visibility="visible")
        #with colE2:
        #    newTime=newDate
        #    st.time_input("Enter new time", value=newTime, help=None, on_change=None, args=None, kwargs=None, disabled=False, label_visibility="visible")
    #####
            
with TAB4:
    st.write("We all live under and share the same sky! We are all to disconnected from nature. We need to reconnect with the nature within ourselves. One way to reconnect with ourselves is to reconnect with nature. Awareness of the phases of the moon and the positions of the sun and planets ... and even the drarf planet Pluto ... can help us recoonect with our own natures. Celestial awareness can help us reconnect with our true nature by helping us step back from our intense engagements at work, in the news, with social media and in other places.")
    
    
with TAB5:
    st.write("This app was developed to promote celestial awareness, and most particularly, of the rising and setting times of the Sun and the Moon and the phases of the Moon.")
    st.write("Celestial Companion is distributed to the web using [Streamlit](https://streamlit.io), an open-source [Python](https://www.python.org/) package. Celestial positions are calcuated in Python with [PyEphem](https://rhodesmill.org/pyephem/index.html), another open-source Python pacakge. Rising and setting times are approximate, based on the latitude and longitude returned from the request to the user's browser or on PyEphem's Chicago coordinates.")
    zImage = streamReadIm('images/'+"zimage.jpg")
    st.image(zImage,caption="Source: Wikipedia")


