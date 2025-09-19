
export const dict = {
  ru: {
    title: "Личный кабинет",
    login: "Вход",
    register: "Регистрация",
    email: "Email",
    password: "Пароль",
    createPayment: "Создать заявку",
    tickets: "Поддержка",
    admin: "Админ",
    logout: "Выйти",
    amount: "Сумма",
    currency: "Валюта",
    country: "Страна",
    description: "Описание",
  },
  en: {
    title: "Personal Cabinet",
    login: "Login",
    register: "Register",
    email: "Email",
    password: "Password",
    createPayment: "Create request",
    tickets: "Support",
    admin: "Admin",
    logout: "Sign out",
    amount: "Amount",
    currency: "Currency",
    country: "Country",
    description: "Description",
  },
  ar: {
    title: "الملف الشخصي",
    login: "تسجيل الدخول",
    register: "تسجيل",
    email: "البريد الإلكتروني",
    password: "كلمة المرور",
    createPayment: "إنشاء طلب",
    tickets: "الدعم",
    admin: "مسؤول",
    logout: "خروج",
    amount: "المبلغ",
    currency: "العملة",
    country: "الدولة",
    description: "الوصف",
  }
}
export function useLang() {
  const key = localStorage.getItem('lang') || 'ru'
  return key
}
export function setLang(key) {
  localStorage.setItem('lang', key)
  location.reload()
}
