from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


edge_driver_path = r"C:/Users/AHMAD/Desktop/pro/msedgedriver.exe"  # Edge driver path
browser_path = r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"  # Edge browser path

# Set up Selenium with Edge
options = webdriver.EdgeOptions()
options.binary_location = browser_path
service = Service(edge_driver_path)
driver = webdriver.Edge(service=service, options=options)
wait = WebDriverWait(driver, 20)

try:
    # Open the login page
    print("Opening the login page...")
    driver.get("https://www.betpawa.co.zm/login")
    time.sleep(2)

    # Enter phone number
    print("Entering phone number...")
    phone_input = driver.find_element(By.ID, "login-form-phoneNumber")
    phone_input.send_keys("970105334")

    # Enter password
    print("Entering password...")
    password_input = driver.find_element(By.ID, "login-form-password-input")
    password_input.send_keys("Z1T2N3C4E5L6@t440")

    # Click the login submit button
    print("Clicking the login submit button...")
    login_submit = driver.find_element(By.CSS_SELECTOR, "input[data-test-id='logInButton']")
    login_submit.click()
    time.sleep(2)

    import datetime

    def get_games():
        # Find all game containers
        return driver.find_elements(By.CSS_SELECTOR, "div.events-list")

    def get_team_odds(game_div, team):
        # team: '1' or '2'
        try:
            odds_elem = game_div.find_element(By.XPATH, f".//span[@class='event-selection' and text()='{team}']/following-sibling::span[@class='event-odds']//span")
            odds_val = float(odds_elem.text)
            odds_btn = game_div.find_element(By.XPATH, f".//span[@class='event-selection' and text()='{team}']/ancestor::span[contains(@class,'bet-price')]")
            return odds_val, odds_btn
        except Exception:
            return None, None

    def place_bet(stake):
        # Wait for betslip input and place bet button
        try:
            stake_input = wait.until(EC.visibility_of_element_located((By.ID, "betslip-form-stake-input")))
            print("Stake input found.")
            stake_input.clear()
            stake_input.send_keys(str(stake))
            print(f"Stake entered: {stake}")
            place_bet_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input.place-bet")))
            place_bet_btn.click()
            print("Bet placed!")
            time.sleep(1)
        except Exception as e:
            print(f"Error in place_bet: {e}")

    bet_history = set()
    stake_amount = 1  # Change as needed

    # After visiting Virtuals, expand all leagues once
    print("Clicking the Virtuals tab...")
    virtuals_tab = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(@class, 'tab-text') and text()='Virtuals']")))
    virtuals_tab.click()
    print("Virtuals tab clicked.")
    time.sleep(2)

    print("Expanding all collapsed leagues...")
    league_separators = driver.find_elements(By.CSS_SELECTOR, "div.separator")
    for sep in league_separators:
        try:
            arrow = sep.find_element(By.CSS_SELECTOR, "svg.icon-arrow")
            use_elem = arrow.find_element(By.TAG_NAME, "use")
            if use_elem.get_attribute("xlink:href") == "#arrow_right":
                arrow.click()
                print("Expanded league:", sep.text)
                time.sleep(0.5)
        except Exception as e:
            print(f"Error expanding league: {e}")

    first_run = True
    while True:
        # On first run, start betting immediately after expanding leagues
        if first_run:
            print("First run: betting immediately after expanding leagues.")
            first_run = False
        else:
            # Wait for timer to be near zero before betting
            while True:
                try:
                    timer_elem = driver.find_element(By.CSS_SELECTOR, "span.kick-off-timer.bold.highlight")
                    timer_text = timer_elem.text.strip()
                    mins, secs = map(int, timer_text.split(":"))
                    total_secs = mins * 60 + secs
                    print(f"Current timer: {timer_text}")
                    # Wait until timer is at or below 3:00 (180 seconds)
                    if total_secs <= 180:
                        print("Timer at or below 3:00, starting betting round...")
                        break
                    else:
                        time.sleep(5)
                except Exception as e:
                    print(f"Timer not found or error: {e}")
                    time.sleep(5)

        print(f"Checking games for arbitrage at {datetime.datetime.now().strftime('%H:%M:%S')}")
        games = get_games()
        for game in games:
            try:
                title_elem = game.find_element(By.CSS_SELECTOR, "div.name h3.title")
                game_name = title_elem.text.strip()
                odds1, btn1 = get_team_odds(game, '1')
                odds2, btn2 = get_team_odds(game, '2')
                if odds1 and odds2 and odds1 > 2.4 and odds2 > 2.4 and game_name not in bet_history:
                    print(f"Arbitrage found: {game_name} | T1: {odds1}, T2: {odds2}")
                    btn1.click()
                    place_bet(stake_amount)
                    btn2.click()
                    place_bet(stake_amount)
                    bet_history.add(game_name)
            except Exception as e:
                print(f"Error processing game: {e}")
        print("Waiting for next round...")
        bet_history.clear()  # Reset history for new games

except Exception as e:
    print(f"An error occurred: {e}")

finally:
    print("Execution finished.")
    #driver.quit()
