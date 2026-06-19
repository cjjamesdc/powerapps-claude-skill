#!/usr/bin/env python3
"""Generate a new screen YAML stub with NZPP-standard header, bottom nav, and
safe-area buffers. Drop the output into <unpacked_src>/Src/<Name>.fx.yaml,
then re-pack.

Usage:
    pa_scaffold_screen.py <ScreenName> <prefix>
    pa_scaffold_screen.py InventoryScreen iv
    pa_scaffold_screen.py InventoryScreen iv > /tmp/src/Src/InventoryScreen.fx.yaml
"""
import sys

TEMPLATE = '''{Screen}Screen As screen:
    Fill: =varColorBg
    OnVisible: =Refresh('NZPP Personnel')

    {p}_HeaderBg As rectangle:
        BorderColor: =varColorNavyDark
        Fill: =varColorNavy
        Height: =104
        Width: =640
        ZIndex: =2

    {p}_HeaderBgGloss As rectangle:
        BorderColor: =RGBA(0,0,0,0)
        Fill: =ColorFade(varColorNavy, 18%)
        Height: =58
        Width: =640
        ZIndex: =3

    {p}_HeaderName As label:
        Color: =RGBA(255,255,255,1)
        FontWeight: =FontWeight.Semibold
        Height: =48
        Size: =17
        Text: =Coalesce(varSupervisorName, varSupervisor.DisplayName, "Not signed in")
        Width: =320
        X: =16
        Y: =60
        ZIndex: =11

    {p}_HeaderTitle As label:
        Align: =Align.Right
        Color: =RGBA(255,255,255,0.85)
        FontWeight: =FontWeight.Semibold
        Height: =48
        Size: =14
        Text: ="{Screen}"
        Width: =244
        X: =308
        Y: =60
        ZIndex: =12

    {p}_Body As label:
        Color: =varColorTextPrimary
        Height: =80
        Size: =18
        Text: ="Replace this with the {Screen} body."
        Width: =576
        X: =32
        Y: =140
        ZIndex: =20

    {p}_nav_BarBg As rectangle:
        BorderColor: =varColorBorder
        BorderThickness: =1
        Fill: =varColorSurface
        Height: =64
        Width: =640
        Y: =1016
        ZIndex: =40

    {p}_nav_BtnOffer As button:
        BorderColor: =RGBA(0,0,0,0)
        Color: =varColorTextMuted
        Fill: =RGBA(0,0,0,0)
        FontWeight: =FontWeight.Semibold
        Height: =64
        OnSelect: =Navigate(OfferScreen, ScreenTransition.None)
        PressedFill: =varColorBg
        Size: =14
        Text: ="Offer"
        Y: =1016
        ZIndex: =42

    {p}_nav_BtnRoster As button:
        BorderColor: =RGBA(0,0,0,0)
        Color: =varColorTextMuted
        Fill: =RGBA(0,0,0,0)
        Height: =64
        OnSelect: =Navigate(RosterScreen, ScreenTransition.None)
        PressedFill: =varColorBg
        Size: =14
        Text: ="Roster"
        X: =160
        Y: =1016
        ZIndex: =43

    {p}_nav_BtnTally As button:
        BorderColor: =RGBA(0,0,0,0)
        Color: =varColorTextMuted
        Fill: =RGBA(0,0,0,0)
        Height: =64
        OnSelect: =Navigate(TallyScreen, ScreenTransition.None)
        PressedFill: =varColorBg
        Size: =14
        Text: ="Tally"
        X: =320
        Y: =1016
        ZIndex: =44

    {p}_nav_BtnSession As button:
        BorderColor: =RGBA(0,0,0,0)
        Color: =varColorTextMuted
        Fill: =RGBA(0,0,0,0)
        Height: =64
        OnSelect: =Navigate(SessionScreen, ScreenTransition.None)
        PressedFill: =varColorBg
        Size: =14
        Text: ="Session"
        X: =480
        Y: =1016
        ZIndex: =45
'''

def main():
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(1)
    screen = sys.argv[1].removesuffix('Screen')
    prefix = sys.argv[2]
    print(TEMPLATE.format(Screen=screen, p=prefix))

if __name__ == '__main__':
    main()
