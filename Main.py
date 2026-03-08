from playwright.sync_api import sync_playwright
import matlab.engine
import matlab
stock_year = 2
print(type(stock_year))
stock_year = input("請輸入查詢年分 (例如 2026): ")
print(type(stock_year))

if not stock_year.strip():
    print('錯誤，日期不可為空!')
    exit()

stock_month = input("請輸入查詢月分 (例如 2): ")
if not stock_month.strip():
    print('錯誤，日期不可為空!')
    exit()

stock_id = input("請輸入股票代碼 (例如 2330): ")
if not stock_id.strip():
    print('錯誤，股票代碼不可為空!')
    exit()

close_prices = []
dates = []

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://www.twse.com.tw/zh/trading/historical/stock-day.html")
    page.select_option('#label0', value=stock_year)
    page.select_option('select[name="mm"]', value=stock_month)
    page.get_by_label("股票代碼").fill(stock_id)
    page.click('button.search')
    page.wait_for_selector('tbody')

    rows = page.locator('tbody tr')
    count = rows.count()

    for i in range(count):
        cells = rows.nth(i).locator('td')
        row_data = cells.all_inner_texts()
        if len(row_data) >= 9:
            date = row_data[0].strip()
            close = row_data[6].strip().replace(',', '')
            try:
                close_prices.append(float(close))
                dates.append(date)
                print(f"{date}  收盤價: {close}")
            except ValueError:
                print(f"跳過無效資料: {row_data}")

    #browser.close()

# 啟動 MATLAB（會自動開啟 MATLAB 視窗）
print("\n正在啟動 MATLAB...")
eng = matlab.engine.start_matlab()

# 把資料傳給 MATLAB
prices_matlab = matlab.double(close_prices)
days_matlab = matlab.double(list(range(1, len(close_prices) + 1)))

# 在 MATLAB 裡畫圖
eng.figure(nargout=0)
eng.plot(days_matlab, prices_matlab, '-o', nargout=0)
eng.title(f'股票 {stock_id} 收盤價 ({stock_year}年{stock_month}月)', nargout=0)
eng.xlabel('交易日（第幾天）', nargout=0)
eng.ylabel('收盤價（元）', nargout=0)
eng.grid('on', nargout=0)

print("圖已畫好！關閉 MATLAB 視窗後程式才會結束。")
input("按 Enter 結束程式...")
eng.quit()
