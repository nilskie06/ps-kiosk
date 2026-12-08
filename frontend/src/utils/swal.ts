import Swal from 'sweetalert2'

// Custom kiosk themed SweetAlert2 instance
const kioskSwal = Swal.mixin({
  background: '#ffffff',
  color: 'var(--text-main)',
  confirmButtonColor: 'var(--primary)',
  cancelButtonColor: '#667085',
  customClass: {
    popup: 'kiosk-swal-popup',
    title: 'kiosk-swal-title',
    htmlContainer: 'kiosk-swal-html',
    confirmButton: 'kiosk-swal-confirm-btn',
    cancelButton: 'kiosk-swal-cancel-btn'
  }
})

export const showSuccess = (title: string, text: string = '') => {
  return kioskSwal.fire({
    icon: 'success',
    title,
    text,
    timer: 2500,
    showConfirmButton: true,
    confirmButtonText: 'OK'
  })
}

export const showError = (title: string, text: string = '') => {
  return kioskSwal.fire({
    icon: 'error',
    title,
    text,
    confirmButtonText: 'Dismiss'
  })
}

export const showWarning = (title: string, text: string = '') => {
  return kioskSwal.fire({
    icon: 'warning',
    title,
    text,
    confirmButtonText: 'Understood'
  })
}

export const showConfirm = async (title: string, text: string = '', confirmButtonText: string = 'Yes, proceed'): Promise<boolean> => {
  const result = await kioskSwal.fire({
    icon: 'question',
    title,
    text,
    showCancelButton: true,
    confirmButtonText,
    cancelButtonText: 'Cancel'
  })
  return result.isConfirmed
}

export default kioskSwal
