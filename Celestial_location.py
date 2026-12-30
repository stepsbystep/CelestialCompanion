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
from geopy.geocoders import Nominatim
import warnings
from Celestial_fns import *

# to get city if coords are available
#@st.cache_resource
def geoloc():
    #with warnings.catch_warnings():
    #    warnings.simplefilter("ignore")
    geolocator = Nominatim(user_agent="celestialgoingson")
    return(geolocator)
    
    #st.set_page_config(layout="centered")
    #localScreenWidth=streamlit_js_eval(js_expressions='screen.width', key = 'SCR')
        
    # https://discuss.streamlit.io/t/streamlit-geolocation/30796
    # https://github.com/aghasemi/streamlit_js_eval/tree/master
    # aghasemi Alireza Ghasemi


#@st.cache_resource
def getCity(lat,long):
    # get approximate location
    geolocator=geoloc()
    if lat == 0 or long == 0:
        return(None)
    geostr=to_string(f"{lat}, {long}")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            location = geolocator.reverse(geostr)
        except:
            return None

        try:
            return(location.raw['address']['city'])
        except KeyError:
            try:
                return(location.raw['address']['town'])
            except:
                return('Not located')

# Location Updating
def Location_Update():
    with st.form("location_update"):
        st.write("Inside the form")
        slider_val = st.slider("Form slider")
        checkbox_val = st.checkbox("Form checkbox")
        # Every form must have a submit button.
        submitted = st.form_submit_button("Submit")
        if submitted:
            st.write("slider", slider_val, "checkbox", checkbox_val)

def DT_Update():
    with st.form("location_update"):
        st.write("Inside the form")
        slider_val = st.slider("Form slider")
        checkbox_val = st.checkbox("Form checkbox")
        # Every form must have a submit button.
        submitted = st.form_submit_button("Submit")
        if submitted:
            st.write("slider", slider_val, "checkbox", checkbox_val)
