# Docker - Build and Usage 

* Docker command below are to build and use this specific repo and not generally valid for any Docker project
* Install **Docker Desktop** from https://docs.docker.com/   
* Go to root-dir of this repo (relative paths used during build)

## 1. Build image 
```
docker build --no-cache -t inf-dis-ch:v0.0.0 -f docker/v2/Dockerfile .
docker build            -t inf-dis-ch:v0.0.0 -f docker/v2/Dockerfile .
```

## 2. Usage 

### 2.1 Creates container from image and start
```
# specify a MAINTENANCE_CODE if you want to use the 'maintenance page'
docker run -d -p 50112:8501 --name infdis-ch-cont -e MAINTENANCE_CODE="your-secret-here"   inf-dis-ch:v0.0.0

# specify API_BASE_URL (facultative - only if url would change)
docker run -d -p 50113:8501 --name infdis-ch-cont -e MAINTENANCE_CODE="your-secret-here" -e API_BASE_URL="https://api.idd.bag.admin.ch/api/v1"    inf-dis-ch:v0.0.0
```

http://localhost:50111  


### 2.2 start container fed by dedicated data service

```
docker volume create swidis_data         

docker run -d --name c1 -v swidis_data:/data swidis-preproc:0.0.0  

docker run -d -p 50113:8501 -e DEPLOY_MODE="data-service" -v swidis_data:/data  inf-dis-ch:v0.0.0    
```

http://localhost:50113  
