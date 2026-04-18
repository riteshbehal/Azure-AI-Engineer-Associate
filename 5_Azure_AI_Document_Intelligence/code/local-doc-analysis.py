from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient

# Here you have put your Azure Form Recognizer endpoint and key


# Path to the local invoice file
local_file_path = r"C:\Users\amanr\Downloads\sample-invoice.pdf"
file_model_id = "prebuilt-invoice"

print(f"\nConnecting to Forms Recognizer at: {endpoint}")
print(f"Analyzing local invoice: {local_file_path}")

# Create client
document_analysis_client = DocumentAnalysisClient(endpoint=endpoint, credential=AzureKeyCredential(key))

# Read and analyze the local PDF
with open(local_file_path, "rb") as f:
    poller = document_analysis_client.begin_analyze_document(model_id=file_model_id, document=f)
    result = poller.result()

# Extract and display invoice fields
for document in result.documents:
    fields = document.fields

    print("\n--- Extracted Invoice Data ---")

    if (customer_name := fields.get("CustomerName")):
        print(f"Customer Name     : {customer_name.value} (Confidence: {customer_name.confidence:.2f})")
    
    if (customer_id := fields.get("CustomerId")):
        print(f"Customer Number   : {customer_id.value} (Confidence: {customer_id.confidence:.2f})")
    
    if (invoice_id := fields.get("InvoiceId")):
        print(f"Invoice Number    : {invoice_id.value} (Confidence: {invoice_id.confidence:.2f})")

    if (invoice_date := fields.get("InvoiceDate")):
        print(f"Invoice Date      : {invoice_date.value} (Confidence: {invoice_date.confidence:.2f})")

    if (vendor_name := fields.get("VendorName")):
        print(f"Vendor Name       : {vendor_name.value} (Confidence: {vendor_name.confidence:.2f})")

    if (billing_address := fields.get("BillingAddress")):
        print(f"Billing Address   : {billing_address.value} (Confidence: {billing_address.confidence:.2f})")

    if (invoice_total := fields.get("InvoiceTotal")):
        print(f"Invoice Total     : {invoice_total.value.symbol}{invoice_total.value.amount} (Confidence: {invoice_total.confidence:.2f})")

    if (total_tax := fields.get("TotalTax")):
        print(f"VAT               : {total_tax.value.symbol}{total_tax.value.amount} (Confidence: {total_tax.confidence:.2f})")

    if (due_date := fields.get("DueDate")):
        print(f"Due Date          : {due_date.value} (Confidence: {due_date.confidence:.2f})")

print("\n--- Analysis Complete ---\n")