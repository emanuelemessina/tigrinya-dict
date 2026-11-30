import { mount } from 'svelte';
import '@fontsource/noto-sans-ethiopic/ethiopic-400.css';
import './app.css';
import App from './App.svelte';

export default mount(App, { target: document.getElementById('app')! });
