<template>
  <div class="page-content">
    <h1 class="page-title">曲艺</h1>
    <p class="page-desc">曲艺是以说唱为主要表现手段的表演艺术，形式多样，内容丰富，深受人民群众喜爱。</p>
  </div>
</template>

<script>
export default {
  name: 'Page5'
}
</script>

<style scoped>
.page-content {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding-top: 60px;
  background: linear-gradient(135deg, #8e24aa, #4a148c);
}

.page-title {
  font-size: 3rem;
  margin-bottom: 20px;
  text-align: center;
}

.page-desc {
  font-size: 1.2rem;
  max-width: 600px;
  line-height: 1.6;
  margin: 0 auto;
  opacity: 0.9;
}
</style>