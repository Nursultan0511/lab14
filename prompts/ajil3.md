# Ажил 3 — локаторын санал

**Ашигласан AI:** ChatGPT (OpenAI; загварын хувилбар тэмдэглэгдээгүй).

> Тэмдэглэл: Эх prompt-ийн үгчилсэн эх хувь төслийн файлд хадгалагдаагүй. Доорх prompt-ыг туршилтын баримт (v2 DOM болон `tests_pw/login.spec.ts`-д хадгалсан локаторын санал)-д тулгуурлан сэргээн бичив.

## Prompt

Доорх нь нэвтрэх товчийн HTML юм. Эхний хувилбарт товч `id="loginBtn"` байсан боловч шинэ хувилбарт DOM өөрчлөгдөж, хуучин `#loginBtn` локатор ажиллахаа больсон. Шинэ DOM-д байгаа “Нэвтрэх” товчийг олох CSS локатор санал болго.

```html
<main>
  <form class="auth-form">
    <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
    <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
    <button class="btn btn-primary" type="submit">Нэвтрэх</button>
  </form>
</main>
```

## AI-ийн хариу

```css
button.btn.btn-primary
```

Төслийн туршилтад энэ саналыг `page.locator('button.btn.btn-primary')` хэлбэрээр ашигласан. Санал `demo-v2.html` дээр ажилласан ([үр дүн](../results/pw-v2-healed.txt)); class нь дизайнтай холбоотой тул дараа нь семантик `getByRole('button', { name: 'Нэвтрэх' })` локаторын тогтвортой байдлыг харьцуулсан.
