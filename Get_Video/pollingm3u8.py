import vlc
import time
from link import urls
# URL HLS
url = urls["Vincom2"]

# Tạo VLC instance
instance = vlc.Instance()

# Tạo media player
player = instance.media_player_new()

# Tạo media từ URL
media = instance.media_new(url)
player.set_media(media)

# Play
player.play()

# Giữ chương trình chạy (nếu không sẽ thoát ngay)
while True:
    state = player.get_state()
    print("Player state:", state)
    time.sleep(1)
