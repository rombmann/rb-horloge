import math, datetime
LAT,LON=46.7785,6.6411
def sun_utc(date, rise=True):
    # NOAA-style algorithm (zenith 90.833)
    N=date.timetuple().tm_yday; lngHour=LON/15
    t=N+((6 if rise else 18)-lngHour)/24
    M=0.9856*t-3.289
    L=(M+1.916*math.sin(math.radians(M))+0.020*math.sin(math.radians(2*M))+282.634)%360
    RA=math.degrees(math.atan(0.91764*math.tan(math.radians(L))))%360
    RA=(RA+(math.floor(L/90)*90-math.floor(RA/90)*90))/15
    sinDec=0.39782*math.sin(math.radians(L)); cosDec=math.cos(math.asin(sinDec))
    cosH=(math.cos(math.radians(90.833))-sinDec*math.sin(math.radians(LAT)))/(cosDec*math.cos(math.radians(LAT)))
    H=(360-math.degrees(math.acos(cosH))) if rise else math.degrees(math.acos(cosH))
    H/=15; T=H+RA-0.06571*t-6.622
    return (T-lngHour)%24
def fmt(hh): 
    m=int(round(hh*60))%1440; return f'{m//60:02d}:{m%60:02d}'
def table():
    out={}
    for d in range(366):
        dt=datetime.date(2028,1,1)+datetime.timedelta(days=d)   # 2028 = leap year, covers 29 Feb
        key=f'{dt.month:02d}{dt.day:02d}'
        r,s=sun_utc(dt,True),sun_utc(dt,False)
        for off in (1,2): out[f'{key}_{off}']=(fmt(r+off),fmt(s+off))
    return out
if __name__=='__main__':
    t=table(); print(t['1207_1'], t['0621_2'], t['0320_1'])
