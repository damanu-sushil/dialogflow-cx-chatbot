
def fetch_gst_details(property_data):
    tax_details = property_data.get('taxDetails', [])

    # Find GST in taxDetails
    gst_details = next((tax for tax in tax_details if tax.get('name') == 'GST'), None)

    if gst_details:
        return gst_details

    else:
        return None