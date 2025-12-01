// Simple UI wiring (kept small since index has an inline fallback)
document.addEventListener('DOMContentLoaded', () => {
  const uploadBtn = document.getElementById('uploadBtn')
  if (!uploadBtn) return
  uploadBtn.addEventListener('click', async () => {
    try {
      console.log('upload button clicked')
      const fi = document.getElementById('fileInput')
      if (!fi) { alert('File input not found'); return }
      if (!fi.files.length) { alert('Select a file'); return }

      // disable button to prevent double submits and give user feedback
      uploadBtn.disabled = true
      const originalText = uploadBtn.textContent
      uploadBtn.textContent = 'Uploading...'

      const fd = new FormData();
      fd.append('file', fi.files[0])

      const res = await fetch('/upload', { method: 'POST', body: fd })
      let data = null
      try {
        data = await res.json()
      } catch (e) {
        const txt = await res.text()
        throw new Error('Server returned non-JSON response: ' + txt)
      }

      if (!res.ok) {
        const err = data && data.error ? data.error : 'Upload failed'
        alert('Error: ' + err)
        console.error('Upload error', res.status, data)
        return
      }

      if (data.fields) {
        const f = data.fields
        // backward-compatible simple fields
        if (f.name) document.getElementById('name').value = f.name
        if (f.email) document.getElementById('email').value = f.email
        if (f.phone) document.getElementById('phone').value = f.phone
        if (f.date) document.getElementById('date').value = f.date

        // nested property
        if (f.property) {
          if (f.property.address_full) document.getElementById('address_full').value = f.property.address_full
          if (f.property.unit) document.getElementById('unit').value = f.property.unit
          if (f.property.city) document.getElementById('city').value = f.property.city
          if (f.property.state) document.getElementById('state').value = f.property.state
          if (f.property.zipcode) document.getElementById('zipcode').value = f.property.zipcode
          if (f.property.bedrooms) document.getElementById('bedrooms').value = f.property.bedrooms
          if (f.property.bathrooms) document.getElementById('bathrooms').value = f.property.bathrooms
          if (f.property.sqft) document.getElementById('sqft').value = f.property.sqft
        }

        // nested lease
        if (f.lease) {
          if (f.lease.tenant_name) document.getElementById('name').value = f.lease.tenant_name
          if (f.lease.tenant_email) document.getElementById('email').value = f.lease.tenant_email
          if (f.lease.tenant_phone) document.getElementById('phone').value = f.lease.tenant_phone
          if (f.lease.rent_amount) document.getElementById('rent_amount').value = f.lease.rent_amount
          if (f.lease.security_deposit) document.getElementById('security_deposit').value = f.lease.security_deposit
          if (f.lease.payment_due_day) document.getElementById('payment_due_day').value = f.lease.payment_due_day
          if (f.lease.start_date) document.getElementById('start_date').value = f.lease.start_date
          if (f.lease.end_date) document.getElementById('end_date').value = f.lease.end_date
          if (typeof f.lease.pets_allowed !== 'undefined') {
            const el = document.getElementById('pets_allowed')
            if (el) el.value = f.lease.pets_allowed
          }
        }
      }
      if (data.text) document.getElementById('rawText').value = data.text
      if (data.debug) {
        const panel = document.getElementById('debugPanel')
        if (panel) panel.textContent = JSON.stringify(data.debug, null, 2)
      }

    } catch (err) {
      console.error('Upload failed', err)
      alert('Upload failed: ' + (err.message || err))
    } finally {
      // restore button state
      try { uploadBtn.disabled = false; uploadBtn.textContent = 'Upload & Extract' } catch (e) {}
    }
  })
})
