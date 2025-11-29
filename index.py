
import argparse
from selenium_browserkit import BrowserManager, Node, By, Utility
from w_metamask import Setup as MetamaskSetup, Auto as MetamaskAuto

PROJECT_URL = "https://points.concrete.xyz/profile"

class Setup:
    def __init__(self, node: Node, profile) -> None:
        self.node = node
        self.profile = profile
        self.metamask_setup = MetamaskSetup(node, profile)

        self.run()

    def run(self):
        self.metamask_setup.run()
        self.node.new_tab(f'{PROJECT_URL}', method="get")
        Utility.wait_time(10)

class Auto:
    def __init__(self, node: Node, profile: dict) -> None:
        self.driver = node._driver
        self.node = node
        self.metamask_auto = MetamaskAuto(node, profile)
        
        self.profile_name = profile.get('profile_name')
        self.seeds = profile.get('seeds')
        self.pwd_wallet = profile.get('pwd_wallet')
    
        self.run()

    def check_login(self):
        if self.node.has_texts('connect your account', wait=10):
                self.node.log('Cần connect')
                return False
        else:
            if self.node.find(By.XPATH, "//div[contains(text(), 'Current Streak')]"):
                self.node.log('Đã logined')
                return True
                
        self.node.log('Không xác định được connect hay chưa')
        return None
    
    def login(self):
        check_login = self.check_login()
        if check_login == True:
            return True
        elif check_login == False:
                self.node.find_and_click(By.XPATH, '//span[normalize-space(text())="Connect"]')
                self.node.find_and_click(By.XPATH, '//div[normalize-space(text())="MetaMask"]')
                self.metamask_auto.confirm("Connect")
                if self.node.has_texts("Verify your account"):
                    self.node.find_and_click(By.XPATH, '//div[normalize-space(text())="Sign message"]') 
                    self.metamask_auto.confirm("Confirm")
                self.node.find(By.XPATH,'//div[contains(text(),"Successfully signed in")]', timeout=60)
                return self.check_login()

        elif check_login == None:
            return None

    def check_in(self):
        buttons = self.node.finds(By.TAG_NAME, 'button')
        for btn in buttons:
            if btn.text.lower() == 'check-in':
                if self.node.click(btn):
                    return True
    def run(self):
        completed = []
        if not self.metamask_auto.run():
            return
        # self.node.new_tab()
        # Utility.wait_time(3)
        self.node.new_tab(f'{PROJECT_URL}', method="get")
        if not self.login():
            self.node.snapshot(f'Login thất bại')
            return
        if self.check_in():
            text = self.node.get_text(By.XPATH, "//div[contains(text(), 'Current Streak')]", wait=10)
            completed.append(f'check-in {text}')
        self.node.snapshot(f'Hoàn thành: {completed}')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--auto', action='store_true', help="Chạy ở chế độ tự động")
    parser.add_argument('--headless', action='store_true', help="Chạy trình duyệt ẩn")
    parser.add_argument('--disable-gpu', action='store_true', help="Tắt GPU")
    args = parser.parse_args()

    profiles = Utility.read_data('profile_name', 'pwd_wallet', 'seeds')
    max_profiles = Utility.read_config('MAX_PROFLIES')

    if not profiles:
        print("Không có dữ liệu để chạy")
        exit()

    browser_manager = BrowserManager(auto_handler=Auto, setup_handler=Setup)
    browser_manager.update_config(
                        headless=args.headless,
                        disable_gpu=args.disable_gpu,
                        use_tele=True,
                        use_ai=False
                    )
    browser_manager.add_extensions('Meta-Wallet-*.crx')
    browser_manager.run_menu(
        profiles=profiles,
        max_concurrent_profiles=max_profiles,
        auto=args.auto
    )