# 太空捕手 (Space Catcher)

這是一個使用 Python 和 Pygame 開發的 2D 休閒遊戲。玩家扮演一隻太空狗狗，目標是接住從天而降的骨頭來賺取金幣，並利用商店系統購買道具來獲得更高的分數。

## 專案介紹

本專案展示了一個完整的遊戲迴圈與狀態機架構，包含以下特色：
- **多角色選擇**：在選單中可以選擇不同的狗狗角色。
- **狀態機管理**：遊戲分為選單 (MENU)、遊玩 (PLAYING)、商店 (SHOP) 和暫停 (PAUSED) 四種狀態。
- **商店系統**：可以使用遊戲內賺取的金幣購買道具（如強力磁鐵）。
- **道具效果**：包含磁鐵效果（自動吸取金幣）與 Fever Mode（金幣加倍）。

## 程式碼架構

本專案主要由 `明倩gemini.py` 作為核心檔案，包含以下主要元件：

### 主要類別 (Classes)

1.  **`Player` (繼承自 `pygame.sprite.Sprite`)**
    *   負責玩家角色的移動、跳躍與重力模擬。
    *   根據選擇的角色載入對應的狗狗圖片。
    *   限制角色移動範圍在視窗內。

2.  **`FallingItem` (繼承自 `pygame.sprite.Sprite`)**
    *   代表從上方落下的物件（骨頭/金幣、Power-up 道具）。
    *   具有隨機生成的位置與掉落速度。
    *   包含磁鐵效果的邏輯（當磁鐵啟動時自動飛向玩家）。

3.  **`GameStateManager`**
    *   遊戲的核心控制器，負責管理所有遊戲狀態的切換。
    *   **資源管理**：處理分數、錢包、道具狀態。
    *   **事件處理 (`handle_events`)**：根據當前狀態處理鍵盤輸入（如購買道具、切換角色、暫停遊戲）。
    *   **更新邏輯 (`update`)**：更新精靈群組、碰撞檢測、計時器管理。
    *   **畫面繪製 (`draw`)**：根據狀態繪製對應的 UI 與遊戲畫面。

### 函式 (Functions)

*   **`load_assets()`**: 載入遊戲所需的圖片資源，並在載入失敗時提供備用的顏色方塊。
*   **`main()`**: 遊戲程式入口，初始化 Pygame、設定視窗並啟動主迴圈。

## 引用函式庫 (Libraries)

本專案依賴以下 Python 函式庫：

*   **`pygame`**: 用於圖形渲染、事件處理與遊戲邏輯。
*   **`sys`**: 用於系統相關操作（如退出程式）。
*   **`random`**: 用於隨機生成掉落物位置與速度。
*   **`math`**: 用於計算距離（如磁鐵效果的向量計算）。

## 架構圖 (Mermaid Architecture)

以下是遊戲類別與系統運作的架構圖：

```mermaid
classDiagram
    class Main {
        +init()
        +game_loop()
    }

    class GameStateManager {
        +state: str
        +total_coins: int
        +player: Player
        +start_game()
        +handle_events()
        +update()
        +draw()
    }

    class Player {
        +gravity: float
        +jump_power: int
        +update()
        +jump()
    }

    class FallingItem {
        +speed: int
        +update()
        +spawn()
    }

    Main --> GameStateManager : Creates & Runs
    GameStateManager --> Player : Controls
    GameStateManager --> FallingItem : Spawns & Manages
    GameStateManager ..> Assets : Loads

    note for GameStateManager "管理狀態:\n MENU, PLAYING,\n SHOP, PAUSED"
```

## 安裝與執行

1.  確保已安裝 Python 以及 `pygame` 套件：
    ```bash
    pip install pygame
    ```
2.  執行遊戲：
    ```bash
    python 明倩gemini.py
    ```
