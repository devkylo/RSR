# RSR
Real‑time Search Word Rankings

[오라클 클라우드]

인스턴스 생성시 세팅 값
1. image : Ubuntu (우분투) 22.04 ver
2. Shape : VM.Standard.E2.1.Micro
3. 네트워킹 설정
   - 사전에 vcn 과 subnet 설정 > IPv4 IP 값 할당 위함
5. .key 값 저장

[WinSCP]
1.인스턴스에서 생성된 값으로 로그인 및 file update
2.필요 설치 파일 생성 후 app.py 실행 (사전에 :5000 포트 값 열리도록 설정)

sudo apt update && sudo apt install -y python3-pip
pip install flask selenium requests beautifulsoup4 webdriver-manager


wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo apt install -y ./google-chrome-stable_current_amd64.deb

sudo iptables -I INPUT 1 -p tcp --dport 5000 -j ACCEPT

nohup python3 app.py &
