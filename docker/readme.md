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
docker run -d -p 50111:8501 --name infdis-ch-cont inf-dis-ch:v0.0.0
```
### 2.2 Local check/usage in browser 
http://localhost:50111  

### 2.3 Stop container
```
docker stop infdis-ch-cont
```

## 3. Clean-up

### 3.1 Remove container
```
docker rm -f infdis-ch-cont
```

### 3.2 Erase image
```
docker rmi inf-dis-ch:v0.0.0
```

