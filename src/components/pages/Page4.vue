<template>
  <div class="page-content">
    <h1 class="page-title">传统戏剧</h1>
    <p class="page-desc">传统戏剧是融合文学、音乐、舞蹈、美术等多种艺术形式的综合性舞台艺术，是中国传统文化的重要载体。</p>
  </div>
</template>

<script>
export default {
  name: 'Page4'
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
  background: linear-gradient(135deg, #e53935, #b71c1c);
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