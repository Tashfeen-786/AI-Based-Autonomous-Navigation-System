"""Capture authentic screenshots from a running local instance using Playwright.

Usage: python scripts/capture_screenshots.py [--base-url http://127.0.0.1:8000]
"""
from __future__ import annotations
import argparse, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'screenshots'; OUT.mkdir(exist_ok=True)

def capture(page, name):
    if page.locator('.toast').count():
        page.wait_for_function("document.querySelectorAll('.toast').length === 0", timeout=7000)
    page.screenshot(path=str(OUT/name), full_page=True)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--base-url',default='http://127.0.0.1:8000');args=parser.parse_args()
    browser_errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        context=browser.new_context(viewport={'width':1440,'height':1000},device_scale_factor=1)
        page=context.new_page(); page.set_default_timeout(10000)
        page.on('pageerror',lambda error:browser_errors.append(str(error)))
        page.goto(args.base_url,wait_until='networkidle');page.wait_for_selector('.hero h1')
        capture(page,'01_Homepage.png')
        page.goto(args.base_url+'/login',wait_until='networkidle');page.wait_for_selector('#auth-form')
        capture(page,'02_Login.png')
        page.goto(args.base_url+'/signup',wait_until='networkidle');page.wait_for_selector('#auth-form')
        capture(page,'03_Signup.png')
        page.goto(args.base_url,wait_until='networkidle');page.locator('[data-guest]').first.click();page.wait_for_selector('.sidebar-user')
        page.wait_for_timeout(150);capture(page,'04_Guest_Access.png')
        assert 'Mohammad Tashfeen' in page.locator('.sidebar-user').inner_text()
        page.locator('.side-nav [data-page="simulator"]').click();page.wait_for_selector('.sim-layout');page.wait_for_timeout(600)
        capture(page,'06_Simulation_Environment.png')
        canvas=page.locator('#sim-canvas'); box=canvas.bounding_box()
        page.locator('[data-mode="goal"]').click()
        canvas.click(position={'x':box['width']*20.5/24,'y':box['height']*5.5/16});page.wait_for_timeout(150)
        capture(page,'07_Start_Goal_Selection.png')
        page.locator('[data-mode="obstacle"]').click()
        canvas.click(position={'x':box['width']*5.5/24,'y':box['height']*10.5/16});page.wait_for_timeout(150)
        capture(page,'08_Obstacle_Placement.png')
        page.locator('[data-plan]').click();page.wait_for_timeout(350)
        assert page.locator('.metric-box b').first.inner_text()!='—'
        capture(page,'09_AStar_Path_Planning.png')
        page.locator('#speed-range').fill('100');page.locator('[data-run]').click();page.wait_for_timeout(520)
        assert 'active' in page.locator('.sim-state').inner_text() or page.locator('.sim-state').inner_text()=='Autonomous navigation active'
        capture(page,'10_Robot_Navigation.png')
        page.locator('[data-dynamic]').first.click();page.wait_for_timeout(400)
        assert int(page.locator('.metric-box b').nth(4).inner_text())>=1
        page.locator('[data-pause]').click()
        capture(page,'11_Obstacle_Avoidance.png')
        page.locator('[data-pause]').click()
        page.wait_for_function("document.querySelector('.sim-state span')?.textContent==='Destination reached'",timeout=15000)
        capture(page,'12_Navigation_Results.png')
        page.locator('[data-stop]').click();assert page.locator('.sim-state span').inner_text()=='Navigation stopped'
        page.locator('[data-reset]').first.click();page.wait_for_function("document.querySelector('.sim-state span')?.textContent==='Route ready'",timeout=5000)
        page.locator('.side-nav [data-page="dashboard"]').click();page.wait_for_timeout(250)
        capture(page,'05_Dashboard.png')
        page.locator('.side-nav [data-page="analytics"]').click();page.wait_for_selector('.data-table tbody tr');page.wait_for_timeout(150)
        capture(page,'13_Analytics.png')
        page.locator('.side-nav [data-page="vision"]').click();page.wait_for_selector('[data-sample]')
        page.locator('[data-sample]').click();page.locator('[data-analyze]').click();page.wait_for_selector('.vision-preview');page.wait_for_timeout(200)
        capture(page,'14_Computer_Vision.png')
        page.locator('.side-nav [data-page="profile"]').click();page.wait_for_selector('#profile-name')
        capture(page,'15_Profile.png')
        page.locator('.side-nav [data-page="settings"]').click();page.wait_for_selector('[data-save-settings]')
        capture(page,'16_Account_Settings.png')
        # Exercise the real browser signup/login/logout UI with a throwaway test account.
        page.locator('[data-logout]').click();page.wait_for_selector('.home-page')
        qa_email=f'browser.qa.{time.time_ns()}@example.test'
        page.goto(args.base_url+'/signup',wait_until='networkidle')
        page.locator('#display-name').fill('Browser QA User');page.locator('#email').fill(qa_email);page.locator('#password').fill('Browser-QA-2026!')
        page.locator('#auth-form button[type=submit]').click();page.wait_for_selector('.sidebar-user')
        assert 'Browser QA User' in page.locator('.sidebar-user').inner_text()
        page.locator('.side-nav [data-page="profile"]').click();page.locator('#profile-name').fill('QA Navigator')
        page.locator('[data-save-profile]').click();page.wait_for_function("document.querySelector('.sidebar-user')?.innerText.includes('QA Navigator')")
        page.locator('.side-nav [data-page="settings"]').click();page.locator('[data-setting="sound"]').click();page.locator('[data-save-settings]').click()
        page.locator('.side-nav [data-page="analytics"]').click()
        with page.expect_download() as download_info:page.locator('[data-export]').click()
        assert download_info.value.suggested_filename=='navigation-run-history.csv'
        page.locator('[data-logout]').click();page.wait_for_selector('.home-page')
        page.goto(args.base_url+'/login',wait_until='networkidle');page.locator('#email').fill(qa_email);page.locator('#password').fill('Browser-QA-2026!')
        page.locator('#auth-form button[type=submit]').click();page.wait_for_selector('.sidebar-user')
        assert 'QA Navigator' in page.locator('.sidebar-user').inner_text()
        # Basic narrow-viewport layout and route-link smoke test.
        mobile=context.new_page();mobile.set_viewport_size({'width':390,'height':844});mobile.goto(args.base_url,wait_until='networkidle')
        mobile.locator('[data-guest]').first.click();mobile.wait_for_selector('.sidebar-user')
        mobile.locator('.side-nav [data-page="simulator"]').click();mobile.wait_for_selector('.sim-layout')
        mobile_overflow=mobile.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth')
        if mobile_overflow: browser_errors.append('Mobile viewport has horizontal overflow.')
        mobile.close();context.close();browser.close()
    if browser_errors:
        print('BROWSER CHECKS FAILED:');print('\n'.join(browser_errors));return 1
    captures=sorted(OUT.glob('*.png'))
    print(f'PASS: {len(captures)} genuine app screenshots saved to {OUT}')
    print('PASS: Guest entry, A* route, map edit, cell-step movement, dynamic replan, arrival, CV, signup/login/logout and mobile layout checks.')
    for item in captures:print(f'  {item.name}: {item.stat().st_size:,} bytes')
    return 0
if __name__=='__main__':raise SystemExit(main())
