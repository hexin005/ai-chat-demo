<template>
  <div id="app">
    <!-- 移除不正确的条件判断，直接显示PageContainer -->
    <PageContainer />
  </div>
</template>

<script>
import PageContainer from './components/PageContainer.vue'

export default {
  name: 'App',
  components: {
    PageContainer
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: "Microsoft YaHei", sans-serif;
  height: 100vh;
  overflow-x: hidden;
}

#app {
  height: 100vh;
}
</style>