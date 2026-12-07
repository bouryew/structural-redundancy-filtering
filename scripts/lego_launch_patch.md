# lego.launch 加 AABB 參數的 patch

## 為什麼要改

`adg.cpp` 改成從 ROS param 讀 `aabb_margin` / `aabb_enabled`,但要讓
`roslaunch ... aabb_margin:=0.1` 能傳得進去,需要在 `lego.launch` 加:
1. `<arg>` 宣告(讓 launch 接受命令列參數)
2. `<param>` 設定(傳給 lego_node)

## 怎麼套用

### 步驟 1:在 container 內或 WSL host 找到檔案

```bash
# WSL host
ls ~/APEX-MR/launch/lego.launch

# 或 container 內
ls /root/catkin_ws/src/APEX-MR/launch/lego.launch
```

### 步驟 2:用 VSCode 或文字編輯器打開 `lego.launch`

### 步驟 3:加 2 行 `<arg>` — 在其他 `<arg name="..."/>` 旁邊任意位置

找到類似這幾行的位置(launch 檔案上半部):

```xml
<arg name="random_shortcut" default="true" />
<arg name="adg_shortcut_time" default="1.0" />
```

在它們**附近**加:

```xml
<arg name="aabb_enabled" default="true" />
<arg name="aabb_margin" default="0.2" />
```

### 步驟 4:加 2 行 `<param>` — 在 lego_node 的 `<node>` block 內

找到 `<node ... name="lego_node" ...>` 那塊,裡面有一堆 `<param name="..." value="$(arg ...)" />`。
找到類似這幾行的地方:

```xml
<param name="adg_shortcut_time" value="$(arg adg_shortcut_time)" />
<param name="sync_shortcut_time" value="$(arg sync_shortcut_time)" />
```

在它們**附近**加:

```xml
<param name="aabb_enabled" value="$(arg aabb_enabled)" />
<param name="aabb_margin" value="$(arg aabb_margin)" />
```

### 步驟 5:存檔,docker cp 進 container,重 build

```bash
# WSL host
docker cp ~/APEX-MR/launch/lego.launch apex_mr-container:/root/catkin_ws/src/APEX-MR/launch/lego.launch

# 進 container
bash ~/APEX-MR/docker/run.sh

# build(launch 改不用 build,但 adg.cpp 改了要 build)
cd /root/catkin_ws
catkin build apex_mr 2>&1 | tail -5
```

### 步驟 6:驗證 — 用不同 margin 跑同一個任務

```bash
# 預設(margin=0.2)
roslaunch apex_mr lego.launch task:=cliff benchmark:=true use_rviz:=false 2>&1 | grep "AABB pre-filter:"
# 應該看到 enabled=1 margin=0.200000

# margin=0.05
roslaunch apex_mr lego.launch task:=cliff benchmark:=true use_rviz:=false aabb_margin:=0.05 2>&1 | grep "AABB pre-filter:"
# 應該看到 enabled=1 margin=0.050000

# 關閉 AABB
roslaunch apex_mr lego.launch task:=cliff benchmark:=true use_rviz:=false aabb_enabled:=false 2>&1 | grep "AABB pre-filter:"
# 應該看到 enabled=0
```

確認 log 顯示對的 margin 值,就 OK 了。
