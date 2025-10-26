def scrape_usa_swimming(driver):
    """Scrape swim times from USA Swimming"""
    print(f"Navigating to USA Swimming times search...")
    
    try:
        driver.get(USA_SWIMMING_TIMES_URL)
        print("Page loaded, waiting for JavaScript to render...")
        
        # Wait longer for JavaScript to load
        time.sleep(5)
        
        # Take a screenshot to see what's actually rendered
        screenshot_path = os.path.join(PROJECT_DIR, "data", "usa_swimming_screenshot.png")
        driver.save_screenshot(screenshot_path)
        print(f"Screenshot saved to {screenshot_path}")
        
        # Save the rendered HTML (after JavaScript)
        page_source = driver.page_source
        debug_file = os.path.join(PROJECT_DIR, "data", "usa_swimming_debug.html")
        with open(debug_file, 'w') as f:
            f.write(page_source)
        print(f"Saved rendered HTML to {debug_file}")
        
        # Try to find elements with more generic selectors
        print("\nLooking for input fields...")
        
        # Wait for any input to appear
        wait = WebDriverWait(driver, 10)
        
        try:
            # Look for any text inputs
            inputs = driver.find_elements(By.TAG_NAME, "input")
            print(f"Found {len(inputs)} input elements")
            
            for i, inp in enumerate(inputs[:10]):  # Check first 10
                try:
                    inp_type = inp.get_attribute("type")
                    inp_name = inp.get_attribute("name")
                    inp_id = inp.get_attribute("id")
                    inp_placeholder = inp.get_attribute("placeholder")
                    inp_class = inp.get_attribute("class")
                    
                    if inp_type not in ['hidden', 'submit']:
                        print(f"  Input {i}: type={inp_type}, name={inp_name}, id={inp_id}")
                        print(f"    placeholder={inp_placeholder}, class={inp_class}")
                except:
                    pass
            
            # Look for buttons
            buttons = driver.find_elements(By.TAG_NAME, "button")
            print(f"\nFound {len(buttons)} button elements")
            for i, btn in enumerate(buttons[:5]):
                try:
                    btn_text = btn.text
                    btn_type = btn.get_attribute("type")
                    print(f"  Button {i}: text='{btn_text}', type={btn_type}")
                except:
                    pass
                    
        except Exception as e:
            print(f"Error finding elements: {e}")
        
        # Check if there's an iframe
        iframes = driver.find_elements(By.TAG_NAME, "iframe")
        if iframes:
            print(f"\nFound {len(iframes)} iframes - the form might be inside one")
            for i, iframe in enumerate(iframes):
                try:
                    src = iframe.get_attribute("src")
                    print(f"  Iframe {i}: src={src}")
                except:
                    pass
        
        print("\n" + "="*60)
        print("NEXT STEPS:")
        print("1. Check the screenshot to see what the page looks like")
        print("2. Check the HTML file for the actual form structure")
        print("3. The form might be in an iframe or loaded by JavaScript")
        print("="*60)
        
        return None
        
    except Exception as e:
        print(f"Error during scraping: {e}")
        import traceback
        traceback.print_exc()
        return None
