import math
D=math.radians; R=math.degrees
EPS=23.4393
def jd(y,m,d,h=0.0):
    if m<=2: y-=1; m+=12
    A=y//100; B=2-A+A//4
    return int(365.25*(y+4716))+int(30.6001*(m+1))+d+B-1524.5+h/24
def sun_lon(j):
    n=j-2451545.0; L=(280.460+0.9856474*n)%360; g=D((357.528+0.9856003*n)%360)
    return (L+1.915*math.sin(g)+0.020*math.sin(2*g))%360
def eot_min(j):
    n=j-2451545.0; L=(280.460+0.9856474*n)%360; lam=sun_lon(j)
    ra=R(math.atan2(math.cos(D(EPS))*math.sin(D(lam)),math.cos(D(lam))))%360
    e=(L-ra+540)%360-180
    return 4*e
def lst(j,lon):
    T=(j-2451545.0)/36525
    g=280.46061837+360.98564736629*(j-2451545)+0.000387933*T*T
    return (g+lon)%360
def mc(ramc):
    return R(math.atan2(math.sin(D(ramc)),math.cos(D(ramc))*math.cos(D(EPS))))%360
def asc(ramc,lat):
    a=R(math.atan2(math.cos(D(ramc)),-(math.sin(D(ramc))*math.cos(D(EPS))+math.tan(D(lat))*math.sin(D(EPS)))))%360
    return a
SIGNS=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
def fmt(l): return f"{int(l%30)}°{int((l%1)*60):02d}' {SIGNS[int(l//30)]}"
if __name__=="__main__":
    # Aidan: 8 Jan 1981 18:40 SAST (16:40 UT), Benoni 26.19S 28.32E
    j=jd(1981,1,8,16+40/60); r=lst(j,28.32)
    print("Sun",fmt(sun_lon(j)),"EoT",round(eot_min(j),1),"ASC",fmt(asc(r,-26.19)),"MC",fmt(mc(r)))
    st=18+40/60+(28.32-30)*4/60+eot_min(j)/60; print("solar time",int(st),round((st%1)*60))
    for m,d in [(1,1),(1,15),(2,1),(2,15),(3,1),(3,15),(4,1),(4,15),(5,1),(5,15),(6,1),(6,15),(7,1),(7,15),(8,1),(8,15),(9,1),(9,15),(10,1),(10,15),(11,1),(11,15),(12,1),(12,15)]:
        print(m,d,round(eot_min(jd(2027,m,d,12))))

def mean_lon(j):
    return (280.460+0.9856474*(j-2451545.0))%360
def ra_of(l):
    return R(math.atan2(math.cos(D(EPS))*math.sin(D(l)),math.cos(D(l))))%360
def lam_of_ra(a):
    return R(math.atan2(math.sin(D(a)),math.cos(D(a))*math.cos(D(EPS))))%360
