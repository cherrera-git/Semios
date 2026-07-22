'''
Created on 2020-09-03

@author: Rishi Uppal

This module contains functions that interacts with a
Zebra printer using ZPL.
'''
import zebra

_PRINTER_NAME = "ZDesigner ZT411-203dpi ZPL"

""" Prints the input strings to a label using the
input printer. """


# def print_label(nin_string, mac_string):
def print_label(mac_string):
    # Guide to the ZPL commands below:
    # ^XA = all command blocks start with this
    # ^FOxxx = Field origin, first number is x, second is y (in printer pixels)
    # ^BXN = QR style barcode - N means normal orientation
    # ^FD = Field start - text or variable after this is what is actually printed
    # ^FS = Field stop, matches the previous ^FD
    # ^ADN = select internal font 'D' with normal orientation
    # ^XZ - all command blocks end with this

    # Each %s is a string variable - the list provided after the command block will
    # be inserted in the order they are encountered

    commands = """

        ^XA
        ^MD15
        ^PR5
        ^FO 70,10
        ^BQN, 2,3
        ^FDHQ,%s^FS


        ^FO 160,25
        ^A0N,20,20
        ^FD%s^FS
        
        ^FO 160,60
        ^A0N,40,40
        ^FD%s^FS

        ^XZ

        """ % (mac_string, mac_string[0:6], mac_string[6:14])

    z = zebra.Zebra()
    z.getqueues()
    z.setqueue(_PRINTER_NAME)
    z.output(commands)

    # Old label format (early 2022)

    '''
    commands = """
        ^XA

        ^FO230,90^GFA,2310,2310,21,,:::::V01E,T01FFE,T0IFE,S07FF8E,R01FE00E,R03F004E,R0F818EE,Q01F014E6,Q01C1DCC6,
        Q03814906,Q0381CE06,Q071EC6E6,Q071E4FB6,Q070C586E,Q0E24700E,Q0E7671CE,Q0E727F4E,K07FFC00E62C0CE,K07IF80E23801C,
        K06003E0E33F71C,K0I60F0E127D1C,K0I6E38E140338,K0612C9CE1C3078,K060C5DCE1FF8F,K077E58CF3031E,K03738AE76007C,
        K03218367C07F8,K031FD367JF,K03B83267IF8,K01903273FFC,K0187CA7,K01C6067,L0E0FF77E1F8,L061C1F7E1F8,L07880F7E1F8,
        L03F01F7E1F8,M0IFE7E1F8,M03FFC7E1F8,Q07E1F8,:::K0FF8I07E1F8J07800FFL01FF,J03IFI07E1IF1F9F807FFEK0IFE,
        J0JFC007E1IF1IF81JF8I03JF8,I01JFE007E1IF1IF83JFCI07JFC,I03KF007E1IF1IF87JFEI0KFE,I07KF807E1IF1IF8LF001LF,
        I0FF807FC07E1F801FFC1FF80FF803FF00FF8,001FE001FE07E1F801FF03FE003FC07FC003FC,
        001FCI0FE07E1F801FE03F8001FE07F8001FE,003F8I07F07E1F801FC07FJ0FE0FFJ0FE,003FJ03F07E1F801FC07FJ07F0FEJ07E,
        007FJ03F87E1F801F807EJ07F1FCJ07E,007EJ01F87E1F801F80FCJ03F1F8,::007EJ01F87E1F801F80FCJ01F1F8,
        007CJ01F87E1F801F80FCJ01F9F,007EJ01F87E1F801F80FCJ01F9F8,:007EJ01F87E1F801F80FCJ03F9F8,
        :007FJ03F87E1F801F80FEJ03F9FC,007FJ03F87E1F801F807EJ07F8FCJ07F,003F8I07F87E1F801F807FJ0FF8FEJ0FE,
        003FCI0FF87E1F801F803F8001FF8FFJ0FE,001FE001FF87E1F801F803FC003FF87F8003FC,
        I0FF007FF87E1FC01F801FF007FF83FE007FC,I0FFE1IF87E1FE01F800FFE3IF81FFC7FF8,I07LF87E0IF1F800MF80LF,
        I03LF87E07FF1F8003LF807JFE,J0JFDF87E07FF1F8001JF9F803JFC,J07IF9F87E01FF1F8I0JF1F800JF,
        J01FFC1F87E007F1F8I01FFC1FI03FFC,,:::::::::gS0C,W01T01C,W01U08,W01,W013800801F0F19E71C3C1E,
        W0184408039198IF88E632,W010241003030CC31C8C32,W010221003830CC30C9833,W010122001E3FCC3089833C,
        W010012I07300C3089830F,W01021J01300C30898303,W01840CI01380C3088C703,W017808003F1FCC31CC7E7E,gG08R01,,g0B,,::^FS
    
        ^FO20,20    
        ^BQN,2,4
        ^FDHQ%s^FS
        ^FO20,145
        ^ADN,20,10
        ^FDph: 510-248-4141^FS
        ^FO20,170
        ^ADN,20,10
        ^FDsupport@altrac.io^FS
        ^FO140,40
        ^ADN,45,30
        ^FD%s^FS
        ^XZ
         """ % (mac_string, mac_string)

    z = zebra.zebra()
    z.getqueues()
    z.setqueue(_PRINTER_NAME)
    z.output(commands)
    '''

labels = ['A06006DRZAXYJZ', 'A06006DGFY6PFY', 'A060065WM4C1VJ', 'A06006CPK7PJZ4', 'A060067R7HV26W', 'A06006IKK987HL', 'A06006BZ6PE3QW', 'A06006M57DERYG', 'A06006HTWVC70Q', 'A06006N0RTM0P0', 'A06006T3K5APH3', 'A0600691DW5LLO']
count = 0
while count < 12:
    print_label(labels[count])
    count += 1