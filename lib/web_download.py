def web_download(FileName):
    
    try:
      import usocket as socket
    except:
      import socket
      
    from time import sleep
    from machine import Pin
    import os
    import network

    import esp
    esp.osdebug(None)
     
    import gc
    gc.collect()

    from machine import Pin
    import onewire, ds18x20, os, time

    def read_ds_sensor():
      roms = ds_sensor.scan()
      #print('Found DS devices: ', roms)
      #print('Temperatures: ')
      ds_sensor.convert_temp()
      msg=""
      for rom in roms:
        temp = ds_sensor.read_temp(rom)
        if isinstance(temp, float):
          msgx = round(temp, 2) 
          #print(temp, end=' ')
          #print('Valid temperature')
          msg+=str(msgx) + ","
      return msg
      #return b'0.0'


    def downloadFile(FileName):
        #content="/dt/ThermalXXX.txt"
        fs=open(FileName, "r")
        contn = fs.read()
        download_web="""<h2>Download </h2><ul>"""
        conn.send('HTTP/1.1 200 OK\n')
        conn.send('Content-Disposition: attachment; filename=ThermalX.csv\n')
        conn.send('Content-Type: text/csv\n')
        conn.send('Connection: close\n\n') 
        conn.write(contn)
           
        fs.close()
        
    def web_page():
      tempe = read_ds_sensor()
      print("reading ", tempe) 
      suhu = tempe.split(",")

      html = """<!DOCTYPE HTML><html><head>
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <link rel="stylesheet" href="https://use.fontawesome.com/releases/v5.7.2/css/all.css" integrity="sha384-fnmOCqbTlWIlj8LyTjo7mOUStjsKC4pOpQbqyi7RrhN7udi9RwhKkMHpvLbHG9Sr" crossorigin="anonymous">
      <style> html { font-family: Arial; display: inline-block; margin: 0px auto; text-align: center; }
        h2 { font-size: 3.0rem; } p { font-size: 3.0rem; } .units { font-size: 1.2rem; } 
        .ds-labels{ font-size: 1.5rem; vertical-align:middle; padding-bottom: 15px; }
      </style></head><body><h2>Thermography Download Page</h2>
      <p><a href="/?led=on"><button class="button">DownLoad</button></a></p>
        
      <p><i class="fas fa-thermometer-half" style="color:#059e8a;"></i> 
        <span class="ds-labels">Sample 1</span>
        <span id="temperature">""" + tempe + """</span>
        <sup class="units">&deg;C</sup>
      </p>
      </body></html>"""
      return html


    ds_pin = Pin(4)
    ds_sensor = ds18x20.DS18X20(onewire.OneWire(ds_pin))
    ap = network.WLAN(network.AP_IF)
    ap.active(0)
    ap.config(essid="Thermography", password="12345678", channel=1, security=4)
    ap.active(1)
    print("WiFi ", ap.ifconfig())

    delta1=10
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('', 80))
    s.listen(5)
    led_on=100
    #Elapse=0
    #tule=read_save(Elapse)
    #print("first temp ", tule)
    #lapTime=printTime(time.time())

    while True:
      #NOW=time.time()
      #cTime=xTime(NOW)
      #if cTime-ref1>=delta1:
      #    saved=read_save(Elapse)
      #    print("add log ", Elapse, saved)
      #    Elapse+=3
       #   ref1=cTime  
      try:
          
        if gc.mem_free() < 102000:
          gc.collect()
        conn, addr = s.accept()
        conn.settimeout(3.0)
        print('Got a connection from %s' % str(addr))
        request = conn.recv(1024)
        conn.settimeout(None)
        request = str(request)
        print('Content = %s' % request)
        led_on = request.find('/?led=on')
        print("status of led-download", led_on)
        
        if led_on==-1:
            response = web_page()
            conn.send('HTTP/1.1 200 OK\n')
            conn.send('Content-Type: text/html\n')
            conn.send('Connection: close\n\n')
            conn.sendall(response)
            
        elif led_on==6:
            downloadFile(FileName)
            
        
        conn.close()    
        
      except OSError as e:
        conn.close()
        print('Connection closed')
      
