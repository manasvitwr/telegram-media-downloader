import os
import time
import argparse
import threading
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

class TelegramDownloader:
    def __init__(self, channel_url, download_dir="downloads"):
        self.channel_url = channel_url
        self.download_dir = download_dir
        self.skip_current = False
        os.makedirs(download_dir, exist_ok=True)
        
    def setup_browser(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)
        self.context = self.browser.new_context(
            accept_downloads=True,
            viewport={'width': 1200, 'height': 800}
        )
        self.page = self.context.new_page()
        
        self.page.set_default_timeout(300000)
        
    def login_if_needed(self):
        print("Loading Telegram Web...")
        try:
            self.page.goto("https://web.telegram.org/a/", wait_until="domcontentloaded")
            print("Telegram Web loaded successfully.")
            
            
            try:
               
                login_indicators = [
                    "text='Log in by phone Number'",
                    "text='Log in by QR Code'",
                    "text='Log in'",
                    "//div[contains(text(), 'Log in')]"
                ]
                
                login_required = False
                for indicator in login_indicators:
                    if self.page.query_selector(indicator):
                        login_required = True
                        break
                
                if login_required:
                    print("=" * 60)
                    print("LOGIN REQUIRED")
                    print("Please log in manually in the browser window.")
                    print("The script will wait until you press Enter after logging in.")
                    print("=" * 60)
                    
                   
                    input("Press Enter after you have successfully logged in...")
                    print("Login confirmed, proceeding...")
                else:
                    print("Already logged in, proceeding...")
                    
            except PlaywrightTimeoutError:
                print("Could not determine login status. Assuming already logged in.")
                
        except PlaywrightTimeoutError:
            print("Telegram is taking too long to load. Please check your internet connection.")
            raise
        except Exception as e:
            print(f"Error loading Telegram: {str(e)}")
            raise
            
    def navigate_to_channel(self):
        print(f"Navigating to channel: {self.channel_url}")
        

        try:
            
            self.page.goto(self.channel_url, wait_until="domcontentloaded")
            print("Channel URL loaded.")
            

            time.sleep(5)
            

            if self.page.query_selector("text='Log in'"):
                print("Unexpected login required. Please log in manually in the browser.")
                input("Press Enter after you have successfully logged in...")
               
                self.page.goto(self.channel_url, wait_until="domcontentloaded")
                time.sleep(5)
            
            
            channel_elements = [
                ".chat-info",  
                ".messages-container",  
                ".message",  
                ".bubble",  
                "[class*='message']",  
                "[class*='chat']",  
            ]
            
            found_elements = []
            for selector in channel_elements:
                elements = self.page.query_selector_all(selector)
                if elements:
                    found_elements.append(f"{selector}: {len(elements)}")
            
            if found_elements:
                print(f"Found channel elements: {', '.join(found_elements)}")
                return True
            else:
                print("No channel elements found. The channel might not be accessible.")
                return False
                
        except Exception as e:
            print(f"Error navigating to channel: {str(e)}")
            return False
    
    def manual_channel_navigation(self):
        print("=" * 60)
        print("MANUAL NAVIGATION REQUIRED")
        print("The script couldn't automatically navigate to your channel.")
        print("Please manually navigate to your channel in the browser window.")
        print("Once you're viewing the channel content, press Enter to continue.")
        print("=" * 60)
        input("Press Enter when you're viewing the channel content...")
        print("Continuing with download process...")
        return True
        
    def scroll_to_top(self):
        print("=" * 60)
        print("SCROLL TO TOP REQUIRED")
        print("Please manually scroll to the VERY TOP of the channel.")
        print("Scroll up until you see the first message in the channel.")
        print("Once you're at the top, press Enter to start the download.")
        print("=" * 60)
        input("Press Enter when you've scrolled to the very top...")
        print("Starting download from the top...")
        
    def find_download_buttons(self):
        print("Looking for download buttons...")
        
       
        time.sleep(3)
        
        
        download_selectors = [
            "[class*='download']",
            "[class*='download-icon']",
            ".icon-download",
            "button:has(svg)",
            "i[class*='download']",
            "i[class*='icon-download']",
            # Telegram-specific selectors
            "[data-role='download']",
            ".btn-download",
            ".download-btn",
            ".download-button"
        ]
        
        download_buttons = []
        
        for selector in download_selectors:
            try:
                buttons = self.page.query_selector_all(selector)
                for button in buttons:
                    # Check if the button is visible and likely a download button
                    if button.is_visible():
                        # Get some context to verify it's a download button
                        button_class = button.get_attribute("class") or ""
                        button_title = button.get_attribute("title") or ""
                        button_text = button.text_content() or ""
                        
                        # Check if it looks like a download button
                        if ("download" in button_class.lower() or 
                            "download" in button_title.lower() or
                            "download" in button_text.lower() or
                            "save" in button_title.lower() or
                            "arrow-down" in button_class.lower()):
                            download_buttons.append(button)
                            print(f"Found download button with selector: {selector}")
            except Exception as e:
                print(f"Error finding buttons with selector {selector}: {str(e)}")
                continue
        
        print(f"Found {len(download_buttons)} potential download buttons")
        return download_buttons
        
    def wait_for_skip_input(self, index, total):
        """Wait for skip input in a separate thread"""
        print(f"\nFile {index+1}/{total}")
        print("You have 5 seconds to press 's' to skip this file...")
        
        # Set up a timer to reset the skip flag
        self.skip_current = False
        start_time = time.time()
        
        while time.time() - start_time < 5:
            try:
                # Check for input without blocking
                try:
                    # For Windows
                    import msvcrt
                    if msvcrt.kbhit():
                        key = msvcrt.getch().decode('utf-8').lower()
                        if key == 's':
                            self.skip_current = True
                            print(f"Skipping file {index+1}")
                            break
                except ImportError:
                    # For Linux/Mac
                    import sys
                    import select
                    if select.select([sys.stdin], [], [], 0.1)[0]:
                        key = sys.stdin.readline().strip().lower()
                        if key == 's':
                            self.skip_current = True
                            print(f"Skipping file {index+1}")
                            break
            except:
                pass
            time.sleep(0.1)
        
    def get_file_info_from_message(self, button):
        """Try to extract file information from the message containing the download button"""
        try:
            # Find the parent message element
            message_element = button.evaluate_handle('''(button) => {
                let el = button.closest(".message, .bubble, [class*='message']");
                return el ? el : button;
            }''')
            
            # Try to extract filename from various elements in the message
            filename_selectors = [
                ".filename",
                ".message-document-name",
                ".message-media-document-name",
                "[class*='file-name']",
                "[class*='filename']",
                ".title"
            ]
            
            for selector in filename_selectors:
                try:
                    name_element = message_element.query_selector(selector)
                    if name_element:
                        filename = name_element.text_content().strip()
                        if filename:
                            # Clean the filename
                            clean_name = "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_', '.')).rstrip()
                            return clean_name
                except:
                    continue
            
            # If we can't find a filename, try to get it from the button's tooltip or title
            button_title = button.get_attribute("title") or ""
            if "download" in button_title.lower() and len(button_title) > 10:
                # Extract potential filename from title
                clean_name = "".join(c for c in button_title if c.isalnum() or c in (' ', '-', '_', '.')).rstrip()
                return clean_name
                
        except Exception as e:
            print(f"Could not extract file info: {str(e)}")
        
        return None
        
    def download_file(self, button, index, total):
        try:
            # Start a thread to wait for skip input
            skip_thread = threading.Thread(target=self.wait_for_skip_input, args=(index, total))
            skip_thread.daemon = True
            skip_thread.start()
            
            # Wait for the skip thread to finish or timeout
            skip_thread.join(timeout=5)
            
            # Check if user wants to skip
            if self.skip_current:
                return
            
            # Try to extract filename from the message
            filename = self.get_file_info_from_message(button)
            
            if not filename:
                # Fallback to index-based naming
                filename = f"file_{index+1:04d}"
            else:
                # Add index prefix to ensure uniqueness
                filename = f"{index+1:04d}_{filename}"
            
            print(f"Downloading {filename} ({index+1}/{total})...")
            
            # Set up download handling with a very long timeout (1 hour)
            with self.page.expect_download(timeout=3600000) as download_info:
                # Try to click the download button
                try:
                    button.scroll_into_view_if_needed()
                    button.click(timeout=30000)
                except Exception as e:
                    print(f"Click failed, trying with JavaScript: {str(e)}")
                    self.page.evaluate('(button) => button.click()', button)
            
            download = download_info.value
            
            # Get the suggested filename from the download as a fallback
            suggested_name = download.suggested_filename
            if suggested_name and not filename.startswith(f"{index+1:04d}_"):
                # Clean the filename
                clean_name = "".join(c for c in suggested_name if c.isalnum() or c in (' ', '-', '_', '.')).rstrip()
                filename = f"{index+1:04d}_{clean_name}"
            
            # Ensure filename is not too long
            if len(filename) > 100:
                name, ext = os.path.splitext(filename)
                filename = name[:100-len(ext)] + ext
            
            # Wait for download to complete and save with proper filename
            filepath = os.path.join(self.download_dir, filename)
            
            
            print(f"Downloading {filename}...", end="", flush=True)
            download.save_as(filepath)
            print(f"✓ Downloaded: {filename}")
            
           
            time.sleep(2)
            
        except Exception as e:
            print(f"✗ Failed to download file {index}: {str(e)}")
            
    def download_all_files(self):
        download_buttons = self.find_download_buttons()
        
        if not download_buttons:
            print("No download buttons found. The channel might not have any downloadable content.")
            return
            
        print(f"Found {len(download_buttons)} download buttons. Starting download process...")
        print("For each file, you have 5 seconds to press 's' to skip it.")
        print("Otherwise, the download will start automatically.")
        print("Large files may take several minutes to download.")
        
        total = len(download_buttons)
        for i, button in enumerate(download_buttons):
            try:
                self.download_file(button, i, total)
            except Exception as e:
                print(f"Skipping file {i} due to error: {str(e)}")
                
                continue
                
    def run(self):
        try:
            print("Setting up browser...")
            self.setup_browser()
            
            print("Checking login status...")
            self.login_if_needed()
            
            print("Navigating to channel...")
            channel_loaded = self.navigate_to_channel()
            
            if not channel_loaded:
                channel_loaded = self.manual_channel_navigation()
            
            if channel_loaded:
                print("Scrolling to top of channel...")
                self.scroll_to_top()
                
                print("Starting download process...")
                self.download_all_files()
                
                print("=" * 60)
                print("Download process completed!")
                print(f"Files saved to: {os.path.abspath(self.download_dir)}")
                print("=" * 60)
            else:
                print("Failed to load channel. Please check the URL and try again.")
            
        except Exception as e:
            print(f"An error occurred: {str(e)}")
            print("You can try running the script again.")
        finally:
            try:
                self.browser.close()
            except:
                pass
            try:
                self.playwright.stop()
            except:
                pass

def main():
    parser = argparse.ArgumentParser(description='Download videos and PDFs from a Telegram channel')
    parser.add_argument('channel_url', help='URL of the Telegram channel to download from')
    parser.add_argument('-d', '--download-dir', default='downloads', 
                       help='Directory to save downloaded files (default: downloads)')
    
    args = parser.parse_args()
    
    downloader = TelegramDownloader(args.channel_url, args.download_dir)
    downloader.run()

if __name__ == "__main__":
    main()